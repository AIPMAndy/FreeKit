"""Local stdio only. Fixed public snapshots. No client-supplied file paths or URLs."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GUIDES = json.loads((ROOT / "guides.json").read_text(encoding="utf8"))
NEWS = json.loads((ROOT / "news.json").read_text(encoding="utf8"))
ROLES = ["student", "early", "lead", "smb"]
OPS = {
    "news": ("List reviewed public advisories", {}),
    "guide": ("Read one public chapter", {"id": {"type": "string", "enum": list(GUIDES)}}),
    "search": ("Literal public topic search. No private data.", {"q": {"type": "string", "minLength": 1, "maxLength": 48}}),
    "recommend": ("Public reading path, no identity or role assignment", {"audience": {"type": "string", "enum": ROLES}}),
    "sources": ("List public editorial links without visiting them", {}),
}
TOOLS = [dict(name="freeguard_"+k, description=d, inputSchema=dict(
    type="object", properties=p, required=list(p), additionalProperties=False),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=False, idempotentHint=True))
    for k,(d,p) in OPS.items()]


def lookup(name, args):
    op = name.removeprefix("freeguard_")
    if name != "freeguard_"+op or op not in OPS or not isinstance(args, dict):
        raise ValueError()
    fields = OPS[op][1]
    if set(args) != set(fields):
        raise ValueError()
    for k,v in args.items():
        if not isinstance(v,str) or not 1 <= len(v.strip()) <= len(v) <= 48 or v not in fields[k].get("enum",[v]):
            raise ValueError()
    if op == "news":
        return NEWS
    if op == "guide":
        return GUIDES[args["id"]]
    if op == "recommend":
        a = args["audience"]
        return {"guide": GUIDES[a], "actions": [
            [n["title"], n["actions"][a], n["source"]] for n in NEWS["items"]]}
    if op == "sources":
        return sorted({n["source"] for n in NEWS["items"]} | {
            url for p in GUIDES.values() for url in re.findall(r"\((https://[^)]+)\)",p["body"])})
    q = args["q"].strip().casefold()
    return dict(guides=[p["url"] for p in GUIDES.values() if q in str(p).casefold()],
                news=[n["id"] for n in NEWS["items"] if q in str(n).casefold()])


def reply(msg):
    if not isinstance(msg,dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"),str):
        return {"jsonrpc":"2.0","id":None,"error":{"code":-32600,"message":"Invalid request"}}
    if "id" not in msg:
        return None
    out = {"jsonrpc":"2.0","id":msg["id"]}
    method = msg["method"]
    try:
        if method == "initialize":
            result = dict(protocolVersion="2025-11-25", capabilities={"tools":{}},
                          serverInfo={"name":"freeguard-public","version":"1.0.0"})
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            p = msg["params"]
            value = lookup(p["name"], p.get("arguments",{}))
            result = {"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}]}
        else:
            return dict(out,error={"code":-32601,"message":"Method not found"})
        return dict(out,result=result)
    except (KeyError,AttributeError,TypeError,ValueError):
        return dict(out,error={"code":-32602,"message":"Invalid arguments"})


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        try:
            response = reply(json.loads(line))
        except (ValueError,RecursionError):
            response = {"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Parse error"}}
        if response is not None:
            print(json.dumps(response),flush=True)
