"""Read two public JSON files, then search locally. Standalone Python 3.9+, standard library only."""

import json
import re
import ssl
import sys
import unicodedata
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

CATALOG = ".well-known/ai-catalog.json"
INDEX = "agent/tools.json"
VERSION = 1
PAGE_SIZE, MAX_LIMIT, MAX_QUERY = 5, 20, 120
MAX_BYTES = 512 * 1024
FIELDS = ("action", "q", "purpose", "category", "lang", "limit", "offset")
LOCALIZED = ("label", "summary", "input", "output", "example", "limits")

# The build embeds the same diagnostics in the static usage contract.
ERRORS = {
    "INVALID_REQUEST": ("请求格式有误", "Invalid request",
                        "发送一个不超过 4096 字节的 UTF-8 JSON 对象，只使用已列出的字段。", "Send one UTF-8 JSON object up to 4096 bytes using only documented fields."),
    "INVALID_QUERY": ("关键词无效", "Invalid search text",
                      f"用 1 到 {MAX_QUERY} 个字符填写关键词，移除控制字符，或省略 q 浏览。", f"Use 1–{MAX_QUERY} characters without control characters, or omit q to browse."),
    "READ_ONLY": ("仅允许检索公开工具", "Public search only",
                  "移除私有数据和操作参数。仅使用 search，不传账号、文件或凭据。", "Use search only. Omit accounts, credentials, files and mutation fields."),
    "INVALID_FILTER": ("筛选值无效", "Invalid filter",
                       "使用 allowed 中的标识或移除这个筛选条件。", "Use an ID from allowed or omit this filter."),
    "INVALID_PAGE": ("分页参数无效", "Invalid pagination",
                     "先用默认分页，再沿 next_offset 继续。", "Start with default pagination and follow next_offset."),
    "NO_MATCH": ("没有匹配的公开工具", "No matching public tools",
                 "缩短关键词或移除筛选条件，发送 {} 可浏览全部工具。", "Shorten the query, drop a filter or browse with {}."),
    "INVALID_SITE": ("站点入口无效", "Invalid site root",
                     "使用 FreeKit 正式 HTTPS 根地址或本机预览根地址，不附查询参数和凭据。", "Use the FreeKit HTTPS root or a loopback preview root, without credentials or query parameters."),
    "ACCESS_DENIED": ("资源访问被拒绝", "Access denied",
                      "只读取匿名公开目录。不要尝试登录或绕开权限。", "Stop at the public directory. Do not request credentials or bypass access controls."),
    "TLS_FAILED": ("无法建立已验证的 TLS 连接", "TLS handshake or verification failed",
                   "检查时钟、信任链与代理，在可信网络复核。保持证书校验开启。", "Check clock, trust store and proxy, then recheck on a trusted route. Keep TLS verification enabled."),
    "UNAVAILABLE": ("当前无法读取工具索引", "Tool index unavailable",
                    "检查站点根地址和版本。可从 llms.txt 查看公开入口，稍后再试。", "Check the site root and release. Consult llms.txt for public links and retry later."),
    "INVALID_INDEX": ("目录格式或版本不兼容", "Invalid or incompatible index",
                      "停止使用该结果，对照 AGENTS.md 检查版本和索引路径。", "Discard this result. Check the format and index path in AGENTS.md."),
}


class SearchError(Exception):
    def __init__(self, code, field=None, allowed=None):
        super().__init__(code)
        self.code, self.field, self.allowed = code, field, allowed

    def result(self, lang):
        messages = ERRORS[self.code]
        k = int(lang == "en")
        error = {"code": self.code, "message": messages[k], "recovery": messages[k + 2]}
        if self.field:
            error["field"] = self.field
        if self.allowed is not None:
            error["allowed"] = list(self.allowed)
        return {"ok": False, "results": [], "error": error}


def parse_json(raw, code):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise SearchError(code)
        return obj
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise SearchError(code) from None


def normalize(value):
    text = unicodedata.normalize("NFKC", value).lower()
    return re.sub(r"[\u00ad\u200b\u2060\ufeff]", "", text).strip()


def validate_request(req):
    if not isinstance(req, dict):
        raise SearchError("INVALID_REQUEST")
    if req.get("action", "search") != "search" or set(req).intersection(
            ("token", "authorization", "cookie", "user", "account", "role", "scope", "file", "private", "url")):
        raise SearchError("READ_ONLY", "action", ["search"])
    if set(req).difference(FIELDS):
        raise SearchError("INVALID_REQUEST", "request", FIELDS)
    if req.get("lang", "zh") not in ("zh", "en"):
        raise SearchError("INVALID_FILTER", "lang", ["zh", "en"])
    for key in ("purpose", "category"):
        if key in req and not isinstance(req[key], str):
            raise SearchError("INVALID_REQUEST", key)
    q = req.get("q", "")
    if not isinstance(q, str) or len(q) > MAX_QUERY or re.search(r"[\x00-\x1f\x7f\ud800-\udfff]", q):
        raise SearchError("INVALID_QUERY", "q")
    if "q" in req and not normalize(q).strip(" ,"):
        raise SearchError("INVALID_QUERY", "q")
    for key, low, high in (("limit", 1, MAX_LIMIT), ("offset", 0, sys.maxsize)):
        if key in req and (type(req[key]) is not int or not low <= req[key] <= high):
            raise SearchError("INVALID_PAGE", key)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def read_json(opener, url):
    # No query text, cookies, secrets or local filenames are sent. No tool links are fetched.
    try:
        request = Request(url, headers={"Accept": "application/json", "User-Agent": "FreeKit-Search/1"})
        with opener.open(request, timeout=10) as response:
            if response.status != 200 or response.headers.get_content_type() != "application/json":
                raise SearchError("INVALID_INDEX")
            data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise SearchError("INVALID_INDEX")
            return parse_json(data, "INVALID_INDEX")
    except HTTPError as exc:
        exc.close()
        raise SearchError("ACCESS_DENIED" if exc.code in (401, 403) else "UNAVAILABLE") from None
    except (OSError, HTTPException) as exc:
        reason = exc.reason if isinstance(exc, URLError) else exc
        raise SearchError("TLS_FAILED" if isinstance(reason, ssl.SSLError) else "UNAVAILABLE") from None


def discover(site):
    root = site.rstrip("/") + "/"
    local = re.fullmatch(r"http://(?:127\.0\.0\.1|localhost):[0-9]{1,5}/(?:[\w-]+/)*", root, re.ASCII)
    if not local and root != "https://k.a6no1.cn/":
        raise SearchError("INVALID_SITE")
    if local and not 1 <= int(urlsplit(root).netloc.split(":")[1]) <= 65535:
        raise SearchError("INVALID_SITE")
    opener = build_opener(ProxyHandler({}) if local else ProxyHandler(), NoRedirect())
    manifest = read_json(opener, root + CATALOG)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("entries"), list):
        raise SearchError("INVALID_INDEX")
    links = [e.get("url") for e in manifest["entries"] if isinstance(e, dict) and
             e.get("type") == "application/json" and str(e.get("identifier")).endswith(":docs:tools")]
    if not links:
        raise SearchError("UNAVAILABLE")
    # A canonical package can be mounted on loopback. Only resolve the known resource locally.
    if len(links) != 1 or links[0] not in ("../" + INDEX, root + INDEX, "https://k.a6no1.cn/" + INDEX):
        raise SearchError("INVALID_INDEX")
    data = read_json(opener, root + INDEX)
    try:
        validate_index(data)
    except (AttributeError, KeyError, TypeError, ValueError):
        raise SearchError("INVALID_INDEX") from None
    return data, root


def validate_index(data):
    if (type(data["version"]) is not int or data["version"] != VERSION
            or data["scope"] != "public-tools" or not isinstance(data["tools"], list)
            or not data["tools"] or not isinstance(data["purposes"], dict)
            or not isinstance(data["categories"], dict)):
        raise ValueError
    names = set()
    for item in data["tools"]:
        name = item["name"]
        if name in names or not re.fullmatch(r"[A-Za-z0-9._-]+", name):
            raise ValueError
        names.add(name)
        if not re.fullmatch(r"https://aipmandy\.github\.io/(?:[a-zA-Z0-9_-]+/)+(?:[a-zA-Z0-9_-]+\.html)?", item["url"]):
            raise ValueError
        if item["category"] not in data["categories"] or not isinstance(item["purposes"], list) or not item["purposes"]:
            raise ValueError
        if any(name not in data["purposes"][p]["tools"] for p in item["purposes"]):
            raise ValueError
        if not isinstance(item["keywords"], list) or not all(isinstance(k, str) for k in item["keywords"]):
            raise ValueError
        for language in ("zh", "en"):
            if not all(isinstance(item[language][k], str) and item[language][k].strip() for k in LOCALIZED):
                raise ValueError
        if "guide" in item:
            if not re.fullmatch(r"[a-z0-9-]+/", item["guide"]):
                raise ValueError
            if not all(isinstance(item["sample"][k], dict) for k in ("input", "expected")):
                raise ValueError


def search(data, root, req):
    lang = req.get("lang", "zh")
    for key, options in (("purpose", data["purposes"]), ("category", data["categories"])):
        if key in req and req[key] not in options:
            raise SearchError("INVALID_FILTER", key, options)
    query = normalize(req.get("q", ""))
    terms = [t for t in re.split(r"[\s,]+", query) if t]
    results = []
    for tool in data["tools"]:
        if "purpose" in req and req["purpose"] not in tool["purposes"]:
            continue
        if "category" in req and req["category"] != tool["category"]:
            continue
        words = [tool["name"], *tool["keywords"], *tool["purposes"]]
        for language in ("zh", "en"):
            words.extend([tool[language]["label"], tool[language]["summary"]])
        text = normalize(" ".join(words))
        if not all(term in text for term in terms):
            continue
        hit = {k: tool[k] for k in ("name", "category", "purposes", "url")}
        hit.update({k: tool[lang][k] for k in LOCALIZED})
        if "guide" in tool:
            hit["guide"] = urljoin(root, ("en/" if lang == "en" else "") + tool["guide"])
            hit["sample"] = {k: tool["sample"][k] for k in ("input", "expected")}
        results.append(hit)
    if not results:
        raise SearchError("NO_MATCH")
    # Stable ordering matches the website's exact-name, prefix, then substring ranking.
    def rank(hit):
        name = normalize(hit["name"])
        return 0 if name == query else 1 if name.startswith(query) else 2 if query in name else 3

    results.sort(key=rank)
    offset, limit = req.get("offset", 0), req.get("limit", PAGE_SIZE)
    if offset >= len(results):
        raise SearchError("INVALID_PAGE", "offset")
    end = offset + limit
    return {"ok": True, "total": len(results), "results": results[offset:end],
            "next_offset": end if end < len(results) else None}


def main(args):
    if args in (["--help"], ["-h"]):
        print(__doc__ + '\npython3 -I scripts/freekit_search.py SITE [JSON]\nIf JSON is omitted, read it from stdin.')
        return 0
    req = {}
    try:
        if len(args) not in (1, 2):
            raise SearchError("INVALID_REQUEST", "arguments")
        raw = args[1].encode("utf-8") if len(args) == 2 else sys.stdin.buffer.read(4097)
        if len(raw) > 4096:
            raise SearchError("INVALID_REQUEST", "request")
        req = parse_json(raw, "INVALID_REQUEST")
        validate_request(req)
        data, root = discover(args[0])
        result = search(data, root, req)
    except SearchError as exc:
        result = exc.result(req.get("lang") if isinstance(req, dict) else "zh")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
