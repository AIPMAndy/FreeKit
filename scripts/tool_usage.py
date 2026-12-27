"""Editorial details missing from projects.json. URLs and approval come from build.validate_rows."""

PURPOSES = {
    "image": ("图片制作与处理", "Image editing"),
    "privacy": ("隐私遮挡", "Redaction"),
    "data": ("数据校验与转换", "Data validation and conversion"),
    "video": ("视频创作", "Video production"),
    "publishing": ("内容发布", "Content publishing"),
    "ai": ("AI 与智能体", "AI and agents"),
    "web": ("网站与网络", "Web and connectivity"),
    "business": ("创业与产品", "Business and launches"),
    "research": ("资料查询", "Research"),
    "life": ("日常生活", "Everyday life"),
}

# Fixed, synthetic inputs for the three public guides. No personal files or automation code.
SAMPLES = {
    "FreePhoto": {
        "input": {"image": "built-in", "long_edge": 1600, "format": "webp"},
        "expected": {"max_long_edge": 1600, "formats": ["webp", "png"]},
    },
    "FreeRedact": {
        "input": {"coverage": 100}, "expected": {"coverage_label": "100%"},
    },
    "FreeJSONL": {
        "input": {"text": '{"id":1}\n{"id":2}'}, "expected": {"valid_rows": 2},
    },
}


def usage(purposes, aliases, zh, en):
    fields = ("input", "output", "example", "limits")
    if len(zh) != len(fields) or len(en) != len(fields):
        raise ValueError("Each tool needs input, output, example and limits in both languages")
    return {"purposes": purposes.split(), "aliases": aliases.split("|"),
            "zh": dict(zip(fields, zh)), "en": dict(zip(fields, en))}


USAGE = {
    "FreePhoto": usage("image", "缩图|减小图片体积|图像压缩|照片压缩|压照片|压缩照片|compress a photo|reduce image size|resize photos|convert images|JPEG",
        ("照片和目标尺寸或格式", "重新编码的图片副本", "选择一张 JPG，长边设为 1600 像素，导出 WebP 并比较大小。", "以浏览器支持的格式为准。转换后体积可能变大。"),
        ("A photo and a target size or format", "A re-encoded image copy", "Select a JPG, set the long edge to 1600 px, export WebP and compare file sizes.", "Format support depends on the browser. The result may be larger.")),
    "FreeRedact": usage("privacy image", "截图脱敏|隐私打码|涂黑|隐藏手机号|hide personal details|black out|redact a screenshot",
        ("需遮挡的截图和敏感区域", "遮挡后的 PNG 副本", "打开测试截图，用实心色块盖住示例手机号，导出并复查 PNG。", "需手动覆盖全部敏感位置。分享前复查导出文件。"),
        ("A screenshot and the areas to cover", "A redacted PNG copy", "Cover a dummy phone number with a solid block, export the PNG and inspect it.", "Mark every sensitive region yourself. Check the exported copy before sharing.")),
    "FreeJSONL": usage("data", "校验JSONL|检查JSONL|JSONL转数组|JSONL转JSON|逐行校验|validate JSONL|check JSONL|convert NDJSON|JSON array",
        ("每行一个 JSON 值的文本或 JSONL 文件", "校验结果、出错行号或 JSON 数组", '分两行粘贴 {"id":1} 和 {"id":2}，校验后转换为 [{"id":1},{"id":2}]。', "检查 JSON 语法，业务字段规则需要另外验证。"),
        ("JSONL file or text with one JSON value per line", "Validation result, error line numbers or a JSON array", 'Paste {"id":1} and {"id":2} on separate lines. Validate and convert to [{"id":1},{"id":2}].', "Checks JSON syntax. Validate business rules separately.")),
    "FreeCover": usage("image publishing", "做封面|封面设计|社交媒体封面|thumbnail|cover design",
        ("标题、平台尺寸和版式", "封面图片", "选小红书尺寸，输入「海边日记」，调整标题位置后导出 PNG。", "发布前检查平台裁切范围和素材授权。"),
        ("Title, platform size and layout", "A cover image", "Pick a Xiaohongshu size, type ‘Sea journal’, adjust the title and export PNG.", "Check the platform crop and your rights to the artwork.")),
    "FreeGIF": usage("image video", "动图制作|制作GIF|图片转GIF|动画|photo to gif|loop",
        ("照片或标题和动画设置", "循环 GIF", "选两张示例照片，预览双图切换后导出 GIF。", "大图和长动画需要更多浏览器内存。"),
        ("Photos or a title and animation settings", "A looping GIF", "Select two sample photos, preview the alternating frames and export a GIF.", "Large frames and longer loops require more browser memory.")),
    "FreeWatermark": usage("image publishing", "水印|批量署名|watermark photos|logo",
        ("图片与署名文字或标志", "带水印的图片副本", "选择两张照片，添加右下角署名「Sample」，先预览再批量导出。", "保留原图并检查署名在每张照片上的位置。"),
        ("Images and a signature or logo", "Watermarked copies", "Add ‘Sample’ to the lower right of two photos, preview and export both.", "Keep originals and check the placement on each photo.")),
    "MDskill-Web": usage("publishing", "排版|文章|公众号|Markdown to WeChat|writing",
        ("Markdown 正文与排版主题", "可复制的排版结果", "粘贴「## 今日笔记」和一段正文，切换主题后复制到草稿。", "目标编辑器可能改变样式，发布前需预览。"),
        ("Markdown text and a theme", "Formatted text for copying", "Paste ‘## Notes’ and a paragraph, select a theme and copy the result to a draft.", "The destination editor may change styles. Preview before publishing.")),
    "AndyIPTest": usage("web", "公网IP|网络环境|连接检查|public IP|network check",
        ("当前浏览器的网络连接", "当前连接的公网信息", "在自己的浏览器中查看当前网络的公网地址。", "结果反映当前连接。不要公开自己的网络标识。"),
        ("The browser’s own connection", "Public connection details", "Open the overview in your own browser to read your public address.", "Results describe this connection. Keep network identifiers private.")),
    "FreeBody": usage("ai", "人体图谱|智能体调度|agent reliability|anatomy",
        ("人体系统或智能体场景", "系统功能与调度机制的对照说明", "选择一个人体系统，查看对应的智能体可靠性说明。", "用于学习系统设计，不提供医学诊断。"),
        ("A body system or an agent scenario", "A comparison with agent coordination", "Select a body system and read its counterpart in agent reliability.", "An educational analogy for systems design. No medical diagnosis.")),
    "FreeCat": usage("life", "猫咪|云养猫|虚拟宠物|virtual pet",
        ("猫屋中的互动选择", "虚拟猫咪互动场景", "打开猫屋，选择一只猫并与它互动。", "在浏览器中体验，目录不会启动互动。"),
        ("A choice in the cat room", "An interactive cat scene", "Enter the room, select a cat and interact with it.", "The experience runs in the browser. Searching does not start it.")),
    "FreeGEO": usage("business web ai", "GEO|AI搜索|引用诊断|AI citations|visibility",
        ("公开页面资料与引用样本", "可复核的问题和改进清单", "选一篇公开文章，记录引用样本，再整理待补的来源。", "样本不代表所有搜索结果，也不保证排名。"),
        ("Public page details and citation samples", "A review checklist and suggested fixes", "Review a public article, record citation samples and list missing sources.", "A sample cannot establish full coverage or guarantee rankings.")),
    "FreeGrant": usage("research business", "创业补贴|查政策|政策筛选|grant|subsidy",
        ("地区与申请条件", "可进一步核实的政策条目", "按所在地区筛选创业扶持项目，再打开政策原文核对条件。", "需到官方来源确认资格和截止日期，工具不会代为申报。"),
        ("Region and eligibility criteria", "Programs to check", "Filter startup programs by region, then check the original eligibility rules.", "Verify eligibility and dates at the official source. No application is filed.")),
    "FreeLaunch": usage("business", "产品上线|发售计划|launch checklist",
        ("产品阶段与发售目标", "发售步骤和待办计划", "为示例产品列出上线前需验证的需求，核对发布步骤。", "只做规划，发布动作需另行确认。"),
        ("Product stage and launch goal", "Launch steps and a plan", "List the assumptions for a sample product and check its launch steps.", "Planning only. Releasing the product is a separate decision.")),
    "FreeLife": usage("life research", "家庭消费|补贴查询|权益|benefits|household",
        ("消费场景与查询条件", "权益条目和原始来源", "选择一个家庭消费场景，打开相关权益条目并查看来源。", "以当地公布的适用范围和有效期为准。"),
        ("Household spending scenario and criteria", "Benefit listings and sources", "Choose a household expense and open the source for a matching benefit.", "Confirm local coverage and dates with the original provider.")),
    "FreePublish": usage("publishing video", "多平台发布|发布清单|视频审核|preflight|publishing checklist",
        ("内容草稿和目标平台", "按平台整理的发布检查项", "用示例视频标题检查目标平台的发布前待办。", "清单不能证明内容已经发布或通过平台审核。"),
        ("Content draft and intended platforms", "A platform-specific publishing checklist", "Review a sample video title against the checklist for a chosen platform.", "A checklist cannot confirm publication or platform approval.")),
    "FreeWealth": usage("business life", "财富模拟|经营测算|scenario planning|financial simulation",
        ("假设收入、支出等参数", "不同假设下的模拟结果", "输入一组虚拟收入和成本，调整成本后比较模拟值。", "模拟不代表真实回款，也不提供收益保证。"),
        ("Hypothetical income and expenses", "Scenario comparisons", "Use fictional revenue and costs, then change costs to compare outcomes.", "Simulations do not establish real receipts or guarantee returns.")),
    "Gemini-Canvas-Video-Kit": usage("video ai", "分镜提示词|录屏演示|storyboard|screen recording",
        ("一个演示主题", "镜头安排和提示词", "输入「演示如何压缩照片」，把步骤拆成镜头并准备录屏。", "完成分镜后还需另行录制。"),
        ("A demo idea", "Scene plan and prompts", "Turn ‘How to compress a photo’ into scenes for a screen recording.", "You still need to record the demo.")),
    "global-opportunity-radar": usage("research business", "市场比较|经济体|全球机会|markets|economies",
        ("目标经济体和指标", "经济指标对照", "选择两个经济体，比较同一指标并核对统计年份。", "指标口径和日期可能不同，需核对来源。"),
        ("Economies and an indicator", "An indicator comparison", "Compare two economies on one indicator and check reporting years.", "Check definitions and dates against the source.")),
    "NolanVideo": usage("video", "分镜表|视频策划|镜头设计|shot list|storyboard",
        ("故事梗概和镜头需求", "拍摄分镜与节奏安排", "把「开箱」拆成全景、细节和使用场景，整理镜头表。", "分镜是拍摄计划，仍需拍摄或制作成片。"),
        ("Story and shot requirements", "Shot list and timing plan", "Break an unboxing into a wide shot, a detail and a use case.", "The shot list still needs to be filmed or produced.")),
    "OSWebsite": usage("web", "个人主页|主题预览|desktop UI|personal website",
        ("主题和设备视图", "桌面式个人网页预览", "选择主题，切换到手机视图检查布局。", "预览不能替代真实设备测试或网站部署。"),
        ("A theme and device view", "Desktop-style personal site preview", "Pick a theme and switch to the phone view to inspect the layout.", "A preview does not deploy a site or replace device testing.")),
    "FreeLocalAI": usage("ai", "模型选型|本地部署|本地模型|on-device models|local AI",
        ("设备、内存和用途", "可进一步评估的模型和部署步骤", "按设备内存筛选本地模型，打开候选模型的部署说明。", "需自行确认硬件、许可和磁盘空间。查询不会安装模型。"),
        ("Device, memory and use case", "Candidate models and setup instructions", "Filter models by available memory and review the setup notes for one.", "Check hardware, license and disk space. Search does not install a model.")),
}
