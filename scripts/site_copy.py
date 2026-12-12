"""Localized FreeKit labels, task guides and search vocabulary."""

CATEGORIES = {
    "all": ("全部", "All"),
    "ai": ("AI 与智能体", "AI & agents"),
    "design": ("设计与媒体", "Design & media"),
    "dev": ("开发与效率", "Development"),
    "business": ("创业与获客", "Business"),
    "career": ("求职与成长", "Career"),
    "research": ("科研与知识", "Research"),
    "other": ("其他项目", "Other projects"),
}

KINDS = {
    "all": ("所有类型", "All types"),
    "online": ("在线入口", "Available online"),
    "webtool": ("网页工具", "Browser tools"),
    "tool": ("工具", "Tool"),
    "directory": ("资源库", "Directory"),
    "guide": ("指南", "Guide"),
    "skill": ("Skill", "Skill"),
    "site": ("项目站", "Project website"),
    "unreviewed": ("未分类", "Uncategorized"),
}

WEBSITE_STATUS = {
    "verified": ("入口已核验", "Public site verified"),
    "source_only": ("仅源码", "Source only"),
    "restricted": ("访问受限", "Access restricted"),
    "pending": ("网站待核", "Site pending verification"),
}
ENTRY_ACTION = {
    "tool": ("打开工具", "Open tool"),
    "guide": ("在线阅读", "Read online"),
    "site": ("访问网站", "Visit website"),
}
SOURCE_ACTION = ("查看源码", "View source")

COPY = {
    "TITLE": ("FreeKit · 免费网页工具箱与公开项目 · 星觉科技", "FreeKit | Free online tools and public projects by AI Chief Andy"),
    "DESCRIPTION": (
        "在 FreeKit 免费压缩图片、给截图打码或校验 JSONL，无需安装软件。按用途搜索 AI 酋长 Andy 和星觉科技的网页工具、公开项目与实用指南。",
        "Find free tools for image compression, screenshot redaction and JSONL validation. Browse AI resources, developer tools and guides by AI Chief Andy.",
    ),
    "SKIP": ("跳到正文", "Skip to content"),
    "NAV_LABEL": ("主导航", "Main navigation"),
    "CATALOG": ("项目目录", "Browse projects"),
    "GUIDE": ("使用指南", "Quick-start guide"),
    "CONTACT": ("联系 Andy", "Contact Andy"),
    "FAVORITES": ("收藏", "Favorites"),
    "MAKER": ("AI 酋长 Andy · 星觉科技", "AI Chief Andy · Xingjue Technology"),
    "HERO_TITLE": ("打开就能用的", "Your toolbox."),
    "HERO_END": ("网页工具箱。", "In a browser."),
    "HERO_DESCRIPTION": (
        "压缩图片、截图打码、校验 JSONL。",
        "Compress photos, redact screenshots and catch JSONL errors.",
    ),
    "INSTALL": ("免费使用，无需安装软件。", "Free to use, no installation required."),
    "BEGIN": ("开始使用", "Get started"),
    "FIND": ("搜索工具", "Find a tool"),
    "DEMO": ("样图转格式", "Convert sample"),
    "FORMAT": ("选择图片格式", "Image format"),
    "DOWNLOAD": ("下载", "Save"),
    "SAMPLE_ALT": ("转格式示例图，晨光照在云间的雪山上", "Sample for conversion. A snowy peak above clouds at sunrise."),
    "PHOTO_LINK": ("用 FreePhoto 转换图片", "Convert images in FreePhoto"),
    "SEARCH_LABEL": ("搜索项目", "Search projects"),
    "SEARCH_PLACEHOLDER": ("搜工具或用途，如截图打码", "Search by name or task"),
    "CLEAR_SEARCH": ("清空搜索", "Clear search"),
    "COVERAGE": ("{total} 个项目 · {online} 个在线入口 · {tools} 个网页工具", "{total} projects · {online} online, including {tools} browser tools"),
    "SPOTLIGHT": ("常用工具", "Quick tools"),
    "RESULTS": ("{count} 个项目", "{count} projects"),
    "CATEGORY_LABEL": ("项目分类", "Project categories"),
    "KIND_LABEL": ("类型", "Type"),
    "NO_RESULTS": ("没有匹配项目", "No matching projects"),
    "NO_RESULTS_HELP": ("试试更短的关键词，或重置筛选。", "Try a shorter search or reset the filters."),
    "RESET": ("重置筛选", "Reset filters"),
    "GUIDE_INTRO": ("从三项常见任务开始，说明和操作入口都在这里。", "Start with a common task and open the tool that handles it."),
    "ONLINE_QUESTION": ("怎样找到可以直接打开的工具？", "How do I find projects I can open online?"),
    "ONLINE_ANSWER": (
        "在类型筛选中选择「网页工具」可以直接使用工具。选择「在线入口」还能找到网站和指南。各项目的具体操作和许可请查看原说明。",
        "Choose Browser tools for hands-on tasks, or Available online to see verified public tools, project websites and guides. See each project for its workflow and license.",
    ),
    "LICENSE_QUESTION": ("可以复用这些项目吗？", "Can I reuse these projects?"),
    "LICENSE_ANSWER": (
        "各项目的代码许可和内容授权以源码库中的说明为准。",
        "Check each project’s repository for its code license and any separate terms for content.",
    ),
    "CONTACT_BODY": (
        "AI 酋长 Andy / 星觉科技。企业 AI 获客、项目合作或个人 AI 陪跑，可从官网了解服务，也可添加微信联系。",
        "AI Chief Andy and Xingjue Technology. For business growth, project partnerships or personal AI coaching, see the official sites or reach out on WeChat.",
    ),
    "TOP": ("回到顶部", "Back to top"),
    "EXAMPLE_TITLE": ("发布产品演示前，先遮挡内部信息", "Prepare a product screenshot for sharing"),
    "EXAMPLE_BODY": (
        "录制产品教程后，检查截图里的工单号、账号名和通知。用实心色块盖住敏感区域，导出后再打开成品检查一遍。",
        "Before posting a product tutorial, check screenshots for ticket IDs, account names and notifications. Cover sensitive fields with solid blocks, then reopen the export to review it.",
    ),
    "EXAMPLE_TOOL": ("打开 FreeRedact", "Open FreeRedact"),
    "EXAMPLE_FILENAME": ("演示截图", "Product walkthrough"),
    "EXAMPLE_FIELD": ("内部工单号 · SAMPLE-01", "Internal ticket · SAMPLE-01"),
    "EXAMPLE_SAMPLE": ("示例字段", "Example field"),
    "EXAMPLE_CONTROL": ("调整遮挡范围", "Redaction coverage"),
    "SERVICE_BODY": (
        "如果你在用这些工具持续做内容，Andy 的个人 AI + IP 陪跑覆盖选题、内容模板、发布和复盘。",
        "For creators building a repeatable publishing workflow, Andy's coaching covers topic selection, templates, publishing and review.",
    ),
    "SERVICE_CTA": ("了解个人 AI + IP 陪跑", "Explore AI + IP coaching"),
    "WECHAT": ("微信", "WeChat"),
    "COPY_SHORT": ("复制", "Copy"),
    "COPY": ("复制微信号", "Copy WeChat ID"),
    "OFFICIAL_LINKS": ("官方入口", "Official links"),
    "PERSONAL_SITE": ("Andy 个人官网", "Andy's website"),
    "COMPANY_SITE": ("星觉科技公司官网", "Xingjue Technology site"),
}

SCREEN_COPY = {
    "convertError": ("请打开 FreePhoto", "Open FreePhoto"),
    "oneResult": ("{count} 个项目", "{count} project"),
    "results": COPY["RESULTS"],
    "favorite": ("收藏", "Favorite"),
    "unfavorite": ("取消收藏", "Remove favorite"),
    "storageStatus": (
        "浏览器存储不可用或收藏记录损坏，收藏或语言偏好仅在本次会话有效。原收藏记录会保留。",
        "Browser storage is unavailable or saved favorites are invalid. Favorites or language settings are session-only. Invalid saved data is preserved.",
    ),
    "copied": ("已复制微信号 AIPMAndy。", "Copied WeChat ID AIPMAndy."),
    "copyHelp": ("请手动复制微信号 AIPMAndy。", "Copy the WeChat ID AIPMAndy manually."),
}

QUICK_LINKS = (
    ("FreePhoto", "photo", ("压缩图片", "Compress images"), ("本地处理", "On device")),
    ("FreeRedact", "redact", ("截图打码", "Redact screenshots"), ("本地处理", "On device")),
    ("FreeJSONL", "jsonl", ("校验 JSONL", "Validate JSONL"), ("本地校验", "On device")),
    ("FreeToken", "token", ("查 AI 免费额度", "Find free API tiers"), ("额度指南", "Directory")),
)

RECIPES = (
    ("FreePhoto",
        ("压缩或转换图片", "Compress or convert an image"),
        ("选择图片，按用途调整尺寸或输出格式，再下载结果。处理在工具所在浏览器中完成。",
         "Select an image, set the size or output format, then download the result. Processing takes place in your browser.")),
    ("FreeRedact",
        ("分享前遮挡截图信息", "Redact a screenshot before sharing"),
        ("打开截图，用实心方块盖住需要保护的信息，再导出遮挡后的图片。",
         "Open the screenshot, cover sensitive details with solid blocks and export a redacted copy.")),
    ("FreeJSONL",
        ("检查 JSONL 文件", "Check a JSONL file"),
        ("粘贴或选择 JSONL 文件，运行校验并按行号改错。需要 JSON 数组时，可转换并直接下载。",
         "Paste or select a JSONL file, validate it, then fix errors by line number. Convert and download a JSON array when needed.")),
)
