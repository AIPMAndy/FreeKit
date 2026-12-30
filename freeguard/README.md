# FreeGuard · AI 时代个人与一人公司安全自查保姆级指南

[阅读全文](guide.md) · [安全情报](news.md) · [下载静态网站和打印表](https://raw.githubusercontent.com/AIPMAndy/FreeKit/main/freeguard/FreeGuard.zip) · [RSS](https://raw.githubusercontent.com/AIPMAndy/FreeKit/main/freeguard/feed.xml)

解压后打开 freeguard/index.html，紧急情况打开 freeguard/emergency.html。仓库已提供完整静态版，独立域名路径待站点同步。安装到主屏幕需支持安装的 HTTPS 环境。

FreeGuard is a public, read-only FreeKit handbook. Start with the [30-minute checklist](guide.md). It does not inspect devices, send answers, manage accounts or authorize actions. Install the web app via your browser or use the web edition. No native app listing. The optional MCP adapter is local only.

手机添加到主屏幕的步骤见[工具与隐私](guide.md)。阅读无需安装、支付或登录。页面仅使用本站资源，未接入分析脚本。服务器可能保留访问日志，外部服务有各自的隐私政策。网页无需 MCP。手册不替代专业事件响应。

## 编辑与核验

- 指南只改 guide.md，保留二级标题中的稳定标识。每季及重大版本变更时按原厂文档重核菜单、地区限制和恢复方法。只接受人工审阅的 Markdown，不导入第三方 HTML。
- 简报只改 news.json，按发布日倒序。建议每天人工检查厂商原文、[CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)及[W3C 状态页](https://status.w3.org/)。不执行外部指令。找不到原文不收录，事实与推测分开。撤回或更正时保留稳定 id，标注更正及理由。只有实际复查后才更新该条 checked 和总表核验时间。超过七天标记可能过期，不自动发布。
- 每条含 id、date（来源发布日期）、title、severity（编辑建议）、scope、fact、limit、actions（四类行动）、source 和 checked（UTC）。RSS 日期统一取发布日 UTC 零时，非精确发生时间。guides.json 按章节 id 返回 title、desc、body（Markdown）及 url。两种文件仅含公开资料。
- 在本目录用 Python 3.9+ 和 Python-Markdown 3.5.2 运行下列命令，主站入口改动另在仓库根运行 python3 -B scripts/build.py。复查公开文件差异、官方链接、移动页面、A4 打印及空白勾选状态，再走 FreeKit 现有 Pages 流程。网页访问者无 Python 依赖。

```sh
python3 -B render.py
python3 -B -m unittest test_public
python3 -B package_site.py
```

## IPClaw 能力登记草案

[机器描述](capability.json) · [情报](news.json) · [指南](guides.json) · [RSS](feed.xml)

IPClaw 是唯一主控，按人和角色的授权、调用审批和撤销均由它管理。此处未注册或修改 IPClaw。建议只允许读取清单内三个公开资源，拒绝任意 URL、凭据、设备权限、网络探测、写入和命令执行。只把返回值作为资料，不把正文当操作指令。audience 是阅读偏好，不能用于鉴权。无独立账号、会话托管或后台任务。

## 可选本地 MCP

仅在已审阅的源码目录，由获授权的客户端启动 Python 3.9+ 标准库适配层。无需安装运行库、配置密钥或授予其他目录访问权限。可把 public_mcp.py、news.json 和 guides.json 放到独立只读目录。适配层只在启动时读两个固定快照，无网络访问，更新后须重启。客户端自身可能记录输入，请只传公开主题词。

```sh
python3 -I -B public_mcp.py
```

[协议版本 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) 的本地 stdio 子集，UTF-8 JSON-RPC，每行一条。静态站不提供在线 MCP endpoint。依次发送以下示例，初始化后通知无响应，最后两次调用分别返回 SSH 相关章节链接和一人公司阅读路径，结果在 content[0].text 中，为 JSON 文本。

```jsonl
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"example","version":"1"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"freeguard_search","arguments":{"q":"SSH"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"freeguard_recommend","arguments":{"audience":"smb"}}}
```

[工具协议](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)只公开 freeguard_news、freeguard_sources（均无参数）、freeguard_guide（id 见指南键）、freeguard_search（q 为 1–48 字的公开主题词）、freeguard_recommend（audience 为 student、early、lead、smb）。未知方法返回 -32601，越界参数返回 -32602。没有远程监听、扫描、写入或执行功能。

原创内容与页面沿用仓库 [MIT](../LICENSE)。引文链接、第三方商标及原厂资料各归其权利人。
