# FreeKit 公开入口逐项核验

核验时间 2026-12-06T14:19:20Z。从原候选的 142 个项目逐项复核，并补入两个有源码和许可的新公开仓库。目录共 144 项，读取了 144 个公开 README 或托管源码，匿名检查目录内的 162 个候选 URL。

已核验 83 个项目入口（21 个网页工具、50 个在线阅读页、12 个项目站）。原候选 13 个入口均保留，新增 70 个项目直达入口。

仅源码 58 项，待核 3 项，明确访问受限 0 项。一个项目计一个主入口。Sites 镜像和项目子页单独记录，按同一项目归并。

用仓库主页字段、README、GitHub Pages 开启标记及重点部署记录、托管源与两张 sitemap、现有公开 Sites 交叉定位。通过匿名 GET 核对最终页的项目归属、标题与正文。动态页面和有待判断的项目另用 Chromium 验证。技能介绍页和在线指南使用各自的入口类型。仓库资料、参考教程、社媒、状态徽章和无关跳转仅作线索。

候选的所有卡片保留源码入口。逐项候选 URL、最终响应与内容信号可读回 [website-audit.json](website-audit.json)。本轮确认落地页可匿名打开及正文归属，并实际渲染 12 个外部页面。各外部项目的完整功能留待单独验收。

同期 151 个公开仓库与目录的边界亦已核对。Apple-Style-Video-Skill 和 FreeFootage 有实际源码、使用说明及 MIT 许可，作为源码条目加入。FreeAIWorld 当时只有 `.gitignore`，不入目录。[仓库内容](https://api.github.com/repos/AIPMAndy/FreeAIWorld/contents)

## 候选版浏览器验收

在 Chromium 实测隔离预览。桌面可用宽度 1348 像素，手机视口为 390 × 844 和 320 × 844，移动端无横向溢出。搜索、分类与类型组合筛选、无结果状态、收藏、语言切换均通过。收藏在切换语言及刷新后保留。用无效收藏记录复现了中英文提示和会话内收藏。

实际点开 FreeLocalAI 卡片主按钮，浏览器进入模型筛选页。源码入口留在同一卡片。桌面及 390 像素视口均实际打开个人官网和公司官网。三个视口都验证了复制的微信号为 `AIPMAndy`，官方入口都在首屏。预览回归期间捕获的应用控制台错误为 0。

构建、预览打包和 5 个本地 Python 测试均已运行。仓库中的 Playwright CI 脚本待 CI 运行。

## 已核验公开入口

| 项目与源码 | 主入口 | 类型 | 核验内容 | 增量 |
| --- | --- | --- | --- | --- |
| [FreeCover](https://github.com/AIPMAndy/FreeCover) | [打开](https://aipmandy.github.io/FreeCover/editor.html) | 网页工具 | FreeCover 在线封面编辑器 · 免费制作小红书 / 公众号 / X 封面 · 页面标题与项目主题对应，正文包含 让每一个好想法， 都有好封面。、01 发布平台。 | 复核 |
| [FreeFound](https://github.com/AIPMAndy/FreeFound) | [打开](https://aipmandy.github.io/FreeFound/) | 在线阅读 | FreeFound — 先做产品，再谈融资 · 页面标题与项目主题对应，正文包含 先做产品。 再谈融资。、从想法到第一个真实用户。 | 复核 |
| [FreeGIF](https://github.com/AIPMAndy/FreeGIF) | [打开](https://aipmandy.github.io/FreeGIF/) | 网页工具 | FreeGIF · 免费开源动图工厂 · 页面标题与项目主题对应，正文包含 让每一张图 动 起来 ✳、动图工作台 .。 | 复核 |
| [FreePhoto](https://github.com/AIPMAndy/FreePhoto) | [打开](https://aipmandy.github.io/FreePhoto/) | 网页工具 | FreePhoto｜免费在线图片压缩、格式转换、调整尺寸 · 本地处理不上传 · 页面标题与项目主题对应，正文包含 FreePhoto .、每一张照片， 轻一点，自由一点。。 | 复核 |
| [FreeRedact](https://github.com/AIPMAndy/FreeRedact) | [打开](https://aipmandy.github.io/FreeRedact/) | 网页工具 | FreeRedact｜免费在线截图打码工具 · 截图隐私遮挡，本地处理不上传 · 页面标题与项目主题对应，正文包含 截图可以分享。 隐私，留给自己。、开始保护你的截图。 | 复核 |
| [FreeToken](https://github.com/AIPMAndy/FreeToken) | [打开](https://aipmandy.github.io/FreeToken/) | 项目站 | FreeToken｜免费 AI API 与视频生成额度大全 · 页面标题与项目主题对应，正文包含 找免费 AI API， 先看事实。、新专题｜AI 免费额度与会员福利。 | 复核 |
| [FreeWatermark](https://github.com/AIPMAndy/FreeWatermark) | [打开](https://aipmandy.github.io/FreeWatermark/) | 网页工具 | FreeWatermark｜免费在线图片加水印 · 手机可用 · 本地处理 · 页面标题与项目主题对应，正文包含 好内容， 留个名。、先选图片。 | 复核 |
| [FreeAcademia](https://github.com/AIPMAndy/FreeAcademia) | [打开](https://aipmandy.github.io/FreeAcademia/) | 项目站 | FreeAcademia · Free 学术 \| AI 科研资源与资助指南 · 页面标题与项目主题对应，正文包含 科研，不再只是 少数人的特权。、10,000 名科研人员的 Antigravity 免费计划。 | 新增 |
| [FreeDesign](https://github.com/AIPMAndy/FreeDesign) | [打开](https://aipmandy.github.io/inspiration/) | 项目站 | 灵感库 · FreeDesign \| AI酋长Andy · 页面标题与项目主题对应，正文包含 Inspiration. 让 AI 做出更好的设计。、设计资源目录。 | 复核 |
| [FreeESP32](https://github.com/AIPMAndy/FreeESP32) | [打开](https://aipmandy.github.io/FreeESP32/) | 在线阅读 | FreeESP32 — 从零开始做 AI 硬件 \| AI 酋长 Andy · 页面标题与项目主题对应，正文包含 从零开始。 让 AI 走进物理世界。、先选一个想做的。 再学需要的技术。。 | 新增 |
| [FreeNAS](https://github.com/AIPMAndy/FreeNAS) | [打开](https://aipmandy.github.io/FreeNAS/) | 在线阅读 | FreeNAS · AI 时代的 NAS 私有数据中心实战手册 · 页面标题与项目主题对应，正文包含 NAS，不只是硬盘。、FreeNAS · AI 时代的 NAS 私有数据中心实战手册。 | 新增 |
| [LivePPT](https://github.com/AIPMAndy/LivePPT) | [打开](https://aipmandy.github.io/LivePPT/) | 项目站 | LivePPT — Markdown 转交互式 HTML 演示页 · Chromium 显示演示、快速开始及 Markdown 工作流说明。实际转换流程在本地运行。 | 新增 |
| [MDskill-Web](https://github.com/AIPMAndy/MDskill-Web) | [打开](https://aipmandy.github.io/MDskill-Web/) | 网页工具 | MDskill-Web｜免费 Markdown 排版与微信公众号编辑器 · Chromium 展开 Markdown 编辑区、主题列表和实时预览，编辑入口可见。 | 复核 |
| [AI-Awareness-Club](https://github.com/AIPMAndy/AI-Awareness-Club) | [打开](https://aipmandy.github.io/AI-Awareness-Club/) | 项目站 | AI醒觉社（AI Awareness Club）｜让 AI 成为利人利己的力量 · 页面标题与项目主题对应，正文包含 AI 醒觉社 。、三层成长体系。。 | 新增 |
| [ai-china-content-commerce-handbook](https://github.com/AIPMAndy/ai-china-content-commerce-handbook) | [打开](https://aipmandy.github.io/ai-china-content-commerce-handbook/) | 在线阅读 | AI 做中国内容电商｜免费保姆级开源实战教程 · 页面标题与项目主题对应，正文包含 用 AI 做中国内容电商。 从第 1 条内容，到第 1 笔真正的生意。、先选一条适合你的赚钱路径。 | 新增 |
| [ai-cross-border-ecommerce-playbook](https://github.com/AIPMAndy/ai-cross-border-ecommerce-playbook) | [打开](https://aipmandy.github.io/ai-cross-border-ecommerce-playbook/) | 在线阅读 | AI 跨境电商赚钱实战手册 · AI 酋长 Andy · 页面标题与项目主题对应，正文包含 人人都能用 AI 做 跨境电商。、先选路径，不要先开店。。 | 新增 |
| [ai-era-survival-guide](https://github.com/AIPMAndy/ai-era-survival-guide) | [打开](https://aipmandy.github.io/ai-era-survival-guide/) | 在线阅读 | AI时代不被淘汰保姆级攻略｜AI酋长Andy · 页面标题与项目主题对应，正文包含 AI时代不被淘汰 保姆级攻略、我的核心建议。 | 新增 |
| [ai-knowledge-paid-acquisition-handbook](https://github.com/AIPMAndy/ai-knowledge-paid-acquisition-handbook) | [打开](https://aipmandy.github.io/ai-knowledge-paid-acquisition-handbook/) | 在线阅读 | 知识付费行业 AI 获客保姆级攻略｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 知识付费行业 AI 获客 保姆级攻略。、先选一条知识生意路线。 | 新增 |
| [aitoken](https://github.com/AIPMAndy/aitoken) | [打开](https://aipmandy.github.io/aitoken/) | 在线阅读 | AI 会员选购指南（2026 年 12 月）｜aitoken · Chromium 显示按使用场景划分的 AI 会员选购指南。 | 新增 |
| [andy-liquid](https://github.com/AIPMAndy/andy-liquid) | [打开](https://aipmandy.github.io/Andy-Video-Skill/skills/andy-liquid.html) | 在线阅读 | andy-liquid · Andy-Video-Skill · Chromium 显示同作者套餐内的同名技能概览和安装说明。浏览器入口用于阅读。 | 新增 |
| [andy-manim-video](https://github.com/AIPMAndy/andy-manim-video) | [打开](https://aipmandy.github.io/Andy-Video-Skill/skills/andy-manim-video.html) | 在线阅读 | andy-manim-video · Andy-Video-Skill · Chromium 显示同作者套餐内的同名 Manim 技能概览和安装说明。浏览器入口用于阅读。 | 新增 |
| [Andy-Video-Skill](https://github.com/AIPMAndy/Andy-Video-Skill) | [打开](https://aipmandy.github.io/Andy-Video-Skill/) | 项目站 | Andy-Video-Skill \| Open-Source Video Workflows · Chromium 展开同名视频技能目录及独立技能页面。 | 新增 |
| [AndyIPTest](https://github.com/AIPMAndy/AndyIPTest) | [打开](https://aipmandy.github.io/AndyIPTest/) | 网页工具 | AndyIPTest — IP 检测、DNS 泄漏、网络环境工具导航 · 页面标题与项目主题对应，正文包含 把网络 看清楚。、你的公网 IP，现在是什么？。 | 新增 |
| [AndyYoung](https://github.com/AIPMAndy/AndyYoung) | [打开](https://aipmandy.github.io/AndyYoung/) | 在线阅读 | Andy 年轻秘法 · AndyYoung · 页面标题与项目主题对应，正文包含 年轻，不靠秘方。 靠长期行动。、今天只做这三件事。 | 新增 |
| [anthropic-claude-code-agent-handbook](https://github.com/AIPMAndy/anthropic-claude-code-agent-handbook) | [打开](https://aipmandy.github.io/anthropic-claude-code-agent-handbook/) | 在线阅读 | Claude Code 中文教程：Agent 实践图鉴｜AI酋长Andy · 页面标题与项目主题对应，正文包含 Claude Code 中文教程 让 Agent 真正开始做事。、一家公司， 十种工作方式。。 | 新增 |
| [antigravity-guide](https://github.com/AIPMAndy/antigravity-guide) | [打开](https://aipmandy.github.io/antigravity-guide/) | 在线阅读 | Antigravity 保姆级实战教程｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 把想法交给 Agent。 把结果握在自己手里。、7 天，从零走到上线。。 | 新增 |
| [chatgpt-income-handbook](https://github.com/AIPMAndy/chatgpt-income-handbook) | [打开](https://aipmandy.github.io/chatgpt-income-handbook/) | 在线阅读 | ChatGPT 商业实践手册｜从第一份服务到完整交付 · AI酋长Andy · 页面标题与项目主题对应，正文包含 把 ChatGPT 用成 真正的生产力。、一套能复核的工作流。。 | 新增 |
| [china-overseas-network-guide](https://github.com/AIPMAndy/china-overseas-network-guide) | [打开](https://aipmandy.github.io/china-overseas-network-guide/) | 在线阅读 | 在中国海外网络稳定使用保姆级教程 · AI 酋长 Andy · 页面标题与项目主题对应，正文包含 在中国海外网络稳定使用 保姆级教程、在中国海外网络稳定使用保姆级教程。 | 新增 |
| [chinese-international-student-ai-jobs](https://github.com/AIPMAndy/chinese-international-student-ai-jobs) | [打开](https://aipmandy.github.io/chinese-international-student-ai-jobs/) | 在线阅读 | 中国留学生 AI 岗位求职保姆级攻略 · AI酋长Andy · 页面标题与项目主题对应，正文包含 中国留学生 AI 岗位求职 保姆级攻略、每一步，都有交付物。。 | 新增 |
| [chinese-international-student-business-jobs](https://github.com/AIPMAndy/chinese-international-student-business-jobs) | [打开](https://aipmandy.github.io/chinese-international-student-business-jobs/) | 在线阅读 | 中国留学生商科岗位求职保姆级攻略 · AI酋长Andy · 页面标题与项目主题对应，正文包含 把商科学历， 变成岗位证据。、中国留学生 商科岗位求职 保姆级攻略。 | 新增 |
| [chinese-international-student-career-guide](https://github.com/AIPMAndy/chinese-international-student-career-guide) | [打开](https://aipmandy.github.io/chinese-international-student-career-guide/) | 在线阅读 | 中国留学生求职全局保姆级攻略 \| AI酋长Andy · 页面标题与项目主题对应，正文包含 去哪就业， 怎么走这一步。、我能在哪里工作？ 哪一轮招聘接受我？ 最晚什么时候行动？。 | 新增 |
| [chinese-international-student-product-jobs](https://github.com/AIPMAndy/chinese-international-student-product-jobs) | [打开](https://aipmandy.github.io/chinese-international-student-product-jobs/) | 在线阅读 | 中国留学生产品求职 · 实战工作台 \| AI酋长Andy · 页面标题与项目主题对应，正文包含 把产品能力， 做成 拿得出手的证据。、先确定你要走的路。。 | 新增 |
| [chinese-x-creators](https://github.com/AIPMAndy/chinese-x-creators) | [打开](https://aipmandy.github.io/chinese-x-creators/) | 项目站 | 中文 X 创作者商业化图鉴：中文 X（推特）创作者收入与商业模式研究 \| AI 酋长 Andy · 页面标题与项目主题对应，正文包含 找到千万级生意。 拆开每条收入证据。、公开证据比头衔更重要。。 | 新增 |
| [doubao-work-handbook](https://github.com/AIPMAndy/doubao-work-handbook) | [打开](https://aipmandy.github.io/doubao-work-handbook/) | 在线阅读 | 豆包工作保姆级实战攻略 · 从零开始让 AI 真正交付工作 \| AI 酋长 Andy · 页面标题与项目主题对应，正文包含 让 AI 不只会回答。 真正把工作做完。、从一件真实可交付的小事开始。 | 新增 |
| [embodied-ai-product-manager-guide](https://github.com/AIPMAndy/embodied-ai-product-manager-guide) | [打开](https://aipmandy.github.io/embodied-ai-product-manager-guide/) | 在线阅读 | 具身智能产品经理保姆级攻略｜AI酋长Andy · 页面标题与项目主题对应，正文包含 具身智能产品经理 保姆级攻略、先选岗位，再补能力。 | 新增 |
| [fde-handbook](https://github.com/AIPMAndy/fde-handbook) | [打开](https://aipmandy.github.io/fde-handbook/) | 在线阅读 | FDE 保姆级攻略 \| AI 酋长 Andy · 页面标题与项目主题对应，正文包含 FDE 保姆级攻略、从你的背景出发。 | 新增 |
| [FreeBody](https://github.com/AIPMAndy/FreeBody) | [打开](https://aipmandy.github.io/FreeBody/) | 网页工具 | FreeBody — 人体 × Agent · 页面标题与项目主题对应，正文包含 FreeBody.、人体十一大系统。 | 新增 |
| [FreeCat](https://github.com/AIPMAndy/FreeCat) | [打开](https://aipmandy.github.io/FreeCat/room.html) | 网页工具 | FreeCat — Stay a little · Chromium 从首页跳转到 room.html，显示猫咪互动、图鉴和播放控件。 | 新增 |
| [FreeCloud](https://github.com/AIPMAndy/FreeCloud) | [打开](https://aipmandy.github.io/FreeCloud/) | 项目站 | FreeCloud · 发现值得入手的云优惠 · 页面标题与项目主题对应，正文包含 把云成本降下来。 把好想法跑起来。、值得看看的优惠。 | 新增 |
| [FreeGEO](https://github.com/AIPMAndy/FreeGEO) | [打开](https://aipmandy.github.io/FreeGEO/) | 网页工具 | FreeGEO — AI 搜索增长工作台 · 页面标题与项目主题对应，正文包含 先诊断。 再优化。 用证据验证。、GEO 是什么，怎么验证效果？。 | 新增 |
| [FreeGrant](https://github.com/AIPMAndy/FreeGrant) | [打开](https://aipmandy.github.io/FreeGrant/) | 网页工具 | FreeGrant \| 中国创业者政策红利保姆级攻略 · 页面标题与项目主题对应，正文包含 让政策信息差归零。 中国创业者政策红利保姆级攻略、从哪里开始？。 | 新增 |
| [FreeGroup](https://github.com/AIPMAndy/FreeGroup) | [打开](https://aipmandy.github.io/FreeGroup/) | 项目站 | FreeGroup｜免费 AI 学习群入口，按主题选群直接加入 · Chromium 展开群组列表及扫码信息。入群步骤在第三方平台完成。 | 新增 |
| [FreeLaunch](https://github.com/AIPMAndy/FreeLaunch) | [打开](https://aipmandy.github.io/FreeLaunch/) | 网页工具 | FreeLaunch · 发售工作台 · 页面标题与项目主题对应，正文包含 FreeLaunch.、把发售变成可验证的商业系统。。 | 新增 |
| [FreeLife](https://github.com/AIPMAndy/FreeLife) | [打开](https://aipmandy.github.io/FreeLife/) | 网页工具 | FreeLife · 家庭消费省钱攻略 · 页面标题与项目主题对应，正文包含 把生活成本 降到合理的最低。、今日先办。 | 新增 |
| [FreeMacOn](https://github.com/AIPMAndy/FreeMacOn) | [打开](https://aipmandy.github.io/FreeMacOn/) | 项目站 | FreeMacOn — 合上 Mac，让 AI 继续工作。 · 页面标题与项目主题对应，正文包含 合上 Mac。 AI 继续工作。、你休息， 工作流不必停止。。 | 新增 |
| [FreePublish](https://github.com/AIPMAndy/FreePublish) | [打开](https://aipmandy.github.io/FreePublish/) | 网页工具 | FreePublish · 安全多平台内容审核与发布工作台｜AI 酋长 Andy · Chromium 展开内容库、审核、发布计划和记录面板。外部平台的真实发布须按项目自身流程操作。 | 新增 |
| [FreeWealth](https://github.com/AIPMAndy/FreeWealth) | [打开](https://aipmandy.github.io/FreeWealth/) | 网页工具 | FreeWealth · 财富实验室 · Chromium 展开情景输入和模拟结果面板。 | 新增 |
| [Gemini-Canvas-Video-Kit](https://github.com/AIPMAndy/Gemini-Canvas-Video-Kit) | [打开](https://aipmandy.github.io/Gemini-Canvas-Video-Kit/) | 网页工具 | Gemini Canvas Video Kit · 一句话做完整视频 · 页面标题与项目主题对应，正文包含 不做素材。 直接做出 能播放的视频。、三个动作，完成一支视频。。 | 新增 |
| [gemini-handbook](https://github.com/AIPMAndy/gemini-handbook) | [打开](https://aipmandy.github.io/gemini-handbook/) | 在线阅读 | Gemini 保姆级实战攻略｜从零到能交付 · AI酋长Andy · 页面标题与项目主题对应，正文包含 不只是会用 Gemini。 而是学会 真正交付。、先用 10 分钟，做出第一个成果。。 | 新增 |
| [geo-handbook](https://github.com/AIPMAndy/geo-handbook) | [打开](https://aipmandy.github.io/geo-handbook/) | 在线阅读 | GEO Handbook｜从零开始做 GEO · GEO Handbook · 页面标题与项目主题对应，正文包含 一套真正能落地的 GEO 开源系统。、从入门到落地，每一步都有答案。。 | 新增 |
| [github-income-handbook](https://github.com/AIPMAndy/github-income-handbook) | [打开](https://aipmandy.github.io/github-income-handbook/) | 在线阅读 | 用 GitHub 赚钱 · 从 0 到第一笔收入的保姆级攻略 \| AI酋长Andy · 页面标题与项目主题对应，正文包含 用 GitHub， 做成一门生意。、七条变现路线， 先跑通一条，再谈规模化。。 | 新增 |
| [global-opportunity-radar](https://github.com/AIPMAndy/global-opportunity-radar) | [打开](https://aipmandy.github.io/global-opportunity-radar/) | 网页工具 | 全球机会雷达 — 世界在变化，机会在哪里？ · 页面标题与项目主题对应，正文包含 世界在变化。 机会在哪里？、打开地球， 看看世界正在发生什么。。 | 新增 |
| [GoodPaper](https://github.com/AIPMAndy/GoodPaper) | [打开](https://aipmandy.github.io/GoodPaper/) | 项目站 | GoodPaper — 论文格式检查与基础自动排版｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 论文归论文。 格式交给工具。、少跟格式较劲。 先解决最重复的部分。。 | 新增 |
| [google-ai-income-handbook](https://github.com/AIPMAndy/google-ai-income-handbook) | [打开](https://aipmandy.github.io/google-ai-income-handbook/) | 在线阅读 | Google AI 赚钱保姆级实战攻略 · AI 酋长 Andy · 页面标题与项目主题对应，正文包含 不要只会用 AI。 用 AI，交付价值。、Google 负责提供生产力。 客户为 确定的结果 付钱。。 | 新增 |
| [grok-bot-handbook](https://github.com/AIPMAndy/grok-bot-handbook) | [打开](https://aipmandy.github.io/grok-bot-handbook/) | 在线阅读 | Grok Bot 保姆级使用攻略｜26 章中文开源指南 · AI酋长Andy · 页面标题与项目主题对应，正文包含 很多人指望 Agent 全天干活，接任务和管权限还没学会。、先判断有没有资格， 再决定怎么上手。。 | 新增 |
| [how-to-become-an-executive](https://github.com/AIPMAndy/how-to-become-an-executive) | [打开](https://aipmandy.github.io/how-to-become-an-executive/) | 在线阅读 | 普通人成为高管保姆级指南｜AI酋长Andy · 页面标题与项目主题对应，正文包含 普通人成为高管保姆级指南、数据和原始研究就在正文中。 | 新增 |
| [how-to-earn-usd-from-china](https://github.com/AIPMAndy/how-to-earn-usd-from-china) | [打开](https://aipmandy.github.io/how-to-earn-usd-from-china/) | 在线阅读 | 中国人赚美金保姆级攻略｜海外获客、接单、收美元与税务｜AI酋长Andy · 页面标题与项目主题对应，正文包含 中国人赚美金 保姆级攻略、一笔美元收入怎么赚到。 | 新增 |
| [how-to-get-offer](https://github.com/AIPMAndy/how-to-get-offer) | [打开](https://aipmandy.github.io/how-to-get-offer/) | 在线阅读 | 社招拿 Offer 保姆级指南｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 找工作有章法。 拿 Offer 靠证据。、拿 Offer 的六个环节。 | 复核 |
| [how-to-job-hop-and-raise-salary](https://github.com/AIPMAndy/how-to-job-hop-and-raise-salary) | [打开](https://aipmandy.github.io/how-to-job-hop-and-raise-salary/) | 在线阅读 | 普通人跳槽涨薪保姆级指南｜AI酋长Andy · 页面标题与项目主题对应，正文包含 普通人跳槽涨薪保姆级指南、数据和原始研究就在正文中。 | 复核 |
| [how-to-survive-unemployment](https://github.com/AIPMAndy/how-to-survive-unemployment) | [打开](https://aipmandy.github.io/how-to-survive-unemployment/) | 在线阅读 | 失业了咋办？Andy 给你保姆级攻略｜失业怎么办、被裁员后怎么办 · 开源版 · 页面标题与项目主题对应，正文包含 失业了咋办？ 先把下一步做好。、把眼前的事，一件件解决。。 | 复核 |
| [HowToBeAnAICreator](https://github.com/AIPMAndy/HowToBeAnAICreator) | [打开](https://aipmandy.github.io/HowToBeAnAICreator/) | 在线阅读 | 人人都能成为 AI 博主 · AI 酋长 Andy · 页面标题与项目主题对应，正文包含 人人都能成为 AI 博主、你需要的是一套 可以重复的系统。。 | 新增 |
| [HowToMakeMoneyOnYouTube](https://github.com/AIPMAndy/HowToMakeMoneyOnYouTube) | [打开](https://aipmandy.github.io/HowToMakeMoneyOnYouTube/) | 在线阅读 | YouTube 不露脸赚钱保姆级教程 \| AI 酋长 Andy · 页面标题与项目主题对应，正文包含 YouTube 不露脸赚钱、一套完整的方法， 不只是教你剪视频。。 | 新增 |
| [infj-career-growth-guide](https://github.com/AIPMAndy/infj-career-growth-guide) | [打开](https://aipmandy.github.io/infj-career-growth-guide/) | 在线阅读 | INFJ 升职加薪必看书影音指南｜41 部电影、书籍与电视剧 · 页面标题与项目主题对应，正文包含 你很会做事。 也该被看见了。、从一个职场问题开始。。 | 新增 |
| [infj-high-salary-guide](https://github.com/AIPMAndy/infj-high-salary-guide) | [打开](https://aipmandy.github.io/infj-high-salary-guide/) | 在线阅读 | INFJ 职场拿高薪保姆级攻略｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 INFJ 职场 拿高薪 保姆级攻略 .、拿高薪，先抓住 这 6 个杠杆。。 | 新增 |
| [intj-growth-guide](https://github.com/AIPMAndy/intj-growth-guide) | [打开](https://aipmandy.github.io/intj-growth-guide/) | 在线阅读 | INTJ 成长必看书影音图鉴｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 给爱思考的人 一份 更清醒的 成长路线、别再收藏一百部 却一部都没用上。 | 新增 |
| [intj-high-salary-guide](https://github.com/AIPMAndy/intj-high-salary-guide) | [打开](https://aipmandy.github.io/intj-high-salary-guide/) | 在线阅读 | INTJ 职场拿高薪的保姆级攻略 \| AI 酋长 Andy · 页面标题与项目主题对应，正文包含 INTJ 职场 拿高薪 的 保姆级攻略、拿高薪，有 5 个变量。 | 新增 |
| [local-business-ai-growth-handbook](https://github.com/AIPMAndy/local-business-ai-growth-handbook) | [打开](https://aipmandy.github.io/local-business-ai-growth-handbook/) | 在线阅读 | 免费教程首页 · 本地生意 AI 获客保姆级攻略 · 页面标题与项目主题对应，正文包含 附近有客户， 为什么找不到你？、每一步都要回到真实生意。。 | 新增 |
| [muse-guide](https://github.com/AIPMAndy/muse-guide) | [打开](https://aipmandy.github.io/muse-guide/) | 在线阅读 | Muse 保姆级使用攻略 · AI 酋长 Andy · 页面标题与项目主题对应，正文包含 Muse 保姆级 使用攻略 .、让 AI 真正把事做完。 每一步，都能核验。。 | 新增 |
| [NolanVideo](https://github.com/AIPMAndy/NolanVideo) | [打开](https://aipmandy.github.io/NolanVideo/) | 网页工具 | NolanVideo — 先做导演，再用 AI · 页面标题与项目主题对应，正文包含 先做导演， 再用 AI。、导演工作台。 | 新增 |
| [one-person-ai-income-guide](https://github.com/AIPMAndy/one-person-ai-income-guide) | [打开](https://aipmandy.github.io/one-person-ai-income-guide/) | 在线阅读 | 一个人，一台电脑，靠 AI 赚钱｜AI酋长Andy · 页面标题与项目主题对应，正文包含 一个人，一台电脑。 把 AI 变成收入。、从零开始，两小时照着做。 | 新增 |
| [OpenAndy](https://github.com/AIPMAndy/OpenAndy) | [打开](https://aipmandy.github.io/OpenAndy/) | 项目站 | OpenAndy · 把我自己开源 · 页面标题与项目主题对应，正文包含 OpenAndy、我是谁。 | 新增 |
| [OSWebsite](https://github.com/AIPMAndy/OSWebsite) | [打开](https://aipmandy.github.io/OSWebsite/) | 网页工具 | OSWebsite — Your corner of the internet, reimagined. · Chromium 展开工作台、主题和应用列表，可见真实应用控件。 | 新增 |
| [rea-guide-cn](https://github.com/AIPMAndy/rea-guide-cn) | [打开](https://aipmandy.github.io/rea-guide-cn/) | 在线阅读 | REA 逆向万物·保姆级攻略｜AI 酋长 Andy · 页面标题与项目主题对应，正文包含 读懂代码背后的逻辑。 看懂程序。 再创造。、第一次用 REA， 先做这五步。。 | 新增 |
| [restaurant-ai-customer-acquisition-handbook](https://github.com/AIPMAndy/restaurant-ai-customer-acquisition-handbook) | [打开](https://aipmandy.github.io/restaurant-ai-customer-acquisition-handbook/) | 在线阅读 | 首页｜餐饮行业 AI 获客保姆级攻略 · 页面标题与项目主题对应，正文包含 让附近的人 真正走进你的店。、四条门店实战路线。 | 新增 |
| [seo-handbook](https://github.com/AIPMAndy/seo-handbook) | [打开](https://aipmandy.github.io/seo-handbook/) | 在线阅读 | 从零做到可验证增长｜SEO保姆级教程 · 页面标题与项目主题对应，正文包含 不是学会 SEO 术语。 是亲手做出搜索增长。、先让人找到，再让人相信。。 | 新增 |
| [sunxue-practical-guide](https://github.com/AIPMAndy/sunxue-practical-guide) | [打开](https://aipmandy.github.io/sunxue-practical-guide/) | 在线阅读 | 孙学实操攻略 · AI 酋长 Andy · 页面标题与项目主题对应，正文包含 孙学实操攻略、先搞清楚三件事。 | 新增 |
| [threads-income-handbook](https://github.com/AIPMAndy/threads-income-handbook) | [打开](https://aipmandy.github.io/threads-income-handbook/) | 在线阅读 | Threads 赚钱保姆级攻略 2026｜从零起号到真实成交 - AI酋长Andy · 页面标题与项目主题对应，正文包含 先有客户。 再谈流量。、你的账号卡在哪一步？ 30 秒做一次漏斗诊断。。 | 新增 |
| [wechat-account-launch-handbook](https://github.com/AIPMAndy/wechat-account-launch-handbook) | [打开](https://aipmandy.github.io/wechat-account-launch-handbook/) | 在线阅读 | 微信公众号起号保姆级攻略｜从0到1、30天SOP、品牌商单与变现｜AI酋长Andy · 页面标题与项目主题对应，正文包含 从第一篇文章， 到一个 可持续 的公众号。、先选收入模式，再决定发什么。。 | 新增 |
| [workbuddy-handbook](https://github.com/AIPMAndy/workbuddy-handbook) | [打开](https://aipmandy.github.io/workbuddy-handbook/) | 在线阅读 | WorkBuddy 从零到精通｜免费保姆级实战手册 · AI酋长Andy · 页面标题与项目主题对应，正文包含 不是学会聊天。 是学会交付。、先让 WorkBuddy 交付一个真实文件。 | 新增 |
| [x-income-handbook](https://github.com/AIPMAndy/x-income-handbook) | [打开](https://aipmandy.github.io/x-income-handbook/) | 在线阅读 | X 赚钱保姆级攻略 2026 · AI酋长Andy · 页面标题与项目主题对应，正文包含 曝光很多。 然后呢？、先选对赚钱路径。 同样的粉丝数，生意完全不同。。 | 新增 |
| [xiaohongshu-income-handbook](https://github.com/AIPMAndy/xiaohongshu-income-handbook) | [打开](https://aipmandy.github.io/xiaohongshu-income-handbook/) | 在线阅读 | 小红书起号与变现：30天照做实操手册｜AI酋长Andy · 页面标题与项目主题对应，正文包含 从 0 开始做小红书。 一篇一篇，走到第一单。、今天打开小红书。 照这份清单做。。 | 新增 |
| [FreeLocalAI](https://github.com/AIPMAndy/FreeLocalAI) | [打开](https://aipmandy.github.io/FreeLocalAI/) | 网页工具 | FreeLocalAI · 本地 AI 模型筛选与部署教程 · Chromium 展开设备配置、模型筛选和部署教程。 | 新增 |
| [FreeJSONL](https://github.com/AIPMAndy/AIPMAndy.github.io/tree/main/jsonl-validator) | [打开](https://aipmandy.github.io/jsonl-validator/) | 网页工具 | JSONL Validator & Lossless JSON Converter \| FreeJSONL · 页面标题与项目主题对应，正文包含 JSONL validator & lossless converter、JSONL input。 | 复核 |

## 仅找到公开源码

| 项目与源码 | README / 源文件 | 匿名页面响应 |
| --- | --- | --- |
| [FreeAPI](https://github.com/AIPMAndy/FreeAPI) | [已读](https://github.com/AIPMAndy/FreeAPI/blob/main/README.md) | [404](https://aipmandy.github.io/FreeAPI/) |
| [FreeDocs](https://github.com/AIPMAndy/FreeDocs) | [已读](https://github.com/AIPMAndy/FreeDocs/blob/main/README.md) | [404](https://aipmandy.github.io/FreeDocs/) |
| [FreePassword](https://github.com/AIPMAndy/FreePassword) | [已读](https://github.com/AIPMAndy/FreePassword/blob/main/README.md) | [404](https://aipmandy.github.io/FreePassword/) |
| [3d-dev-skill](https://github.com/AIPMAndy/3d-dev-skill) | [已读](https://github.com/AIPMAndy/3d-dev-skill/blob/main/README.md) | [404](https://aipmandy.github.io/3d-dev-skill/) |
| [ai-invest-agent](https://github.com/AIPMAndy/ai-invest-agent) | [已读](https://github.com/AIPMAndy/ai-invest-agent/blob/main/README.md) | [404](https://aipmandy.github.io/ai-invest-agent/) |
| [Andy-Content-Checker](https://github.com/AIPMAndy/Andy-Content-Checker) | [已读](https://github.com/AIPMAndy/Andy-Content-Checker/blob/main/README.md) | [404](https://aipmandy.github.io/Andy-Content-Checker/) |
| [andy-follows](https://github.com/AIPMAndy/andy-follows) | [已读](https://github.com/AIPMAndy/andy-follows/blob/main/README.md) | [404](https://aipmandy.github.io/andy-follows/) |
| [andy-invest-skill](https://github.com/AIPMAndy/andy-invest-skill) | [已读](https://github.com/AIPMAndy/andy-invest-skill/blob/main/README.md) | [404](https://aipmandy.github.io/andy-invest-skill/) |
| [andy-ip-skill](https://github.com/AIPMAndy/andy-ip-skill) | [已读](https://github.com/AIPMAndy/andy-ip-skill/blob/main/README.md) | [404](https://aipmandy.github.io/andy-ip-skill/) |
| [Andy-Relay](https://github.com/AIPMAndy/Andy-Relay) | [已读](https://github.com/AIPMAndy/Andy-Relay/blob/main/README.md) | [404](https://aipmandy.github.io/Andy-Relay/) |
| [Andy-Writing-Skill](https://github.com/AIPMAndy/Andy-Writing-Skill) | [已读](https://github.com/AIPMAndy/Andy-Writing-Skill/blob/main/README.md) | [404](https://aipmandy.github.io/Andy-Writing-Skill/) |
| [AndyImage](https://github.com/AIPMAndy/AndyImage) | [已读](https://github.com/AIPMAndy/AndyImage/blob/main/README.md) | [404](https://aipmandy.github.io/AndyImage/) |
| [andyline](https://github.com/AIPMAndy/andyline) | [已读](https://github.com/AIPMAndy/andyline/blob/main/README.md) | [404](https://aipmandy.github.io/andyline/) |
| [AndySoul](https://github.com/AIPMAndy/AndySoul) | [已读](https://github.com/AIPMAndy/AndySoul/blob/main/README.md) | [404](https://aipmandy.github.io/AndySoul/) |
| [andytici](https://github.com/AIPMAndy/andytici) | [已读](https://github.com/AIPMAndy/andytici/blob/main/README.md) | [404](https://aipmandy.github.io/andytici/) |
| [awesome-openclaw-skills-CN](https://github.com/AIPMAndy/awesome-openclaw-skills-CN) | [已读](https://github.com/AIPMAndy/awesome-openclaw-skills-CN/blob/main/README.md) | [404](https://aipmandy.github.io/awesome-openclaw-skills-CN/) |
| [awesome-openclaw-use-cases-cn](https://github.com/AIPMAndy/awesome-openclaw-use-cases-cn) | [已读](https://github.com/AIPMAndy/awesome-openclaw-use-cases-cn/blob/main/README.md) | [404](https://aipmandy.github.io/awesome-openclaw-use-cases-cn/) |
| [BPClaw](https://github.com/AIPMAndy/BPClaw) | [已读](https://github.com/AIPMAndy/BPClaw/blob/main/README.md) | [404](https://aipmandy.github.io/BPClaw/) |
| [CEOskill](https://github.com/AIPMAndy/CEOskill) | [已读](https://github.com/AIPMAndy/CEOskill/blob/main/README.md) | [404](https://aipmandy.github.io/CEOskill/) |
| [changying-index-fund-skill](https://github.com/AIPMAndy/changying-index-fund-skill) | [已读](https://github.com/AIPMAndy/changying-index-fund-skill/blob/main/README.md) | [404](https://aipmandy.github.io/changying-index-fund-skill/) |
| [ChiefMotto](https://github.com/AIPMAndy/ChiefMotto) | [已读](https://github.com/AIPMAndy/ChiefMotto/blob/main/README.md) | [404](https://aipmandy.github.io/ChiefMotto/) |
| [ChiefMusic](https://github.com/AIPMAndy/ChiefMusic) | [已读](https://github.com/AIPMAndy/ChiefMusic/blob/main/README.md) | [404](https://aipmandy.github.io/ChiefMusic/) |
| [ClearSkill](https://github.com/AIPMAndy/ClearSkill) | [已读](https://github.com/AIPMAndy/ClearSkill/blob/main/README.md) | [404](https://aipmandy.github.io/ClearSkill/) |
| [copyflow](https://github.com/AIPMAndy/copyflow) | [已读](https://github.com/AIPMAndy/copyflow/blob/main/README.md) | [404](https://aipmandy.github.io/copyflow/) |
| [daichan-skill](https://github.com/AIPMAndy/daichan-skill) | [已读](https://github.com/AIPMAndy/daichan-skill/blob/main/README.md) | [404](https://aipmandy.github.io/daichan-skill/) |
| [DissSkill](https://github.com/AIPMAndy/DissSkill) | [已读](https://github.com/AIPMAndy/DissSkill/blob/main/README.md) | [404](https://aipmandy.github.io/DissSkill/) |
| [dna-memory](https://github.com/AIPMAndy/dna-memory) | [已读](https://github.com/AIPMAndy/dna-memory/blob/main/README.md) | [404](https://aipmandy.github.io/dna-memory/) |
| [DNASkill](https://github.com/AIPMAndy/DNASkill) | [已读](https://github.com/AIPMAndy/DNASkill/blob/main/README.md) | [404](https://aipmandy.github.io/DNASkill/) |
| [fablelearning](https://github.com/AIPMAndy/fablelearning) | [已读](https://github.com/AIPMAndy/fablelearning/blob/main/README.md) | [404](https://aipmandy.github.io/fablelearning/) |
| [FanZhuanSkill](https://github.com/AIPMAndy/FanZhuanSkill) | [已读](https://github.com/AIPMAndy/FanZhuanSkill/blob/main/README.md) | [404](https://aipmandy.github.io/FanZhuanSkill/) |
| [FIREClaw](https://github.com/AIPMAndy/FIREClaw) | [已读](https://github.com/AIPMAndy/FIREClaw/blob/main/README.md) | [404](https://aipmandy.github.io/FIREClaw/) |
| [FreeDanKoe](https://github.com/AIPMAndy/FreeDanKoe) | [已读](https://github.com/AIPMAndy/FreeDanKoe/blob/main/README.md) | [404](https://aipmandy.github.io/FreeDanKoe/) |
| [FreePQC](https://github.com/AIPMAndy/FreePQC) | [已读](https://github.com/AIPMAndy/FreePQC/blob/main/README.md) | [404](https://aipmandy.github.io/FreePQC/) |
| [FreeRiemann](https://github.com/AIPMAndy/FreeRiemann) | [已读](https://github.com/AIPMAndy/FreeRiemann/blob/main/README.md) | [404](https://aipmandy.github.io/FreeRiemann/) |
| [GaoMiDuSkill](https://github.com/AIPMAndy/GaoMiDuSkill) | [已读](https://github.com/AIPMAndy/GaoMiDuSkill/blob/main/README.md) | [404](https://aipmandy.github.io/GaoMiDuSkill/) |
| [github-pages-deploy-skill](https://github.com/AIPMAndy/github-pages-deploy-skill) | [已读](https://github.com/AIPMAndy/github-pages-deploy-skill/blob/main/README.md) | [404](https://aipmandy.github.io/github-pages-deploy-skill/) |
| [goskill](https://github.com/AIPMAndy/goskill) | [已读](https://github.com/AIPMAndy/goskill/blob/main/README.md) | [404](https://aipmandy.github.io/goskill/) |
| [HTMLskill](https://github.com/AIPMAndy/HTMLskill) | [已读](https://github.com/AIPMAndy/HTMLskill/blob/main/README.md) | [404](https://aipmandy.github.io/HTMLskill/) |
| [IPClaw-for-Seniors](https://github.com/AIPMAndy/IPClaw-for-Seniors) | [已读](https://github.com/AIPMAndy/IPClaw-for-Seniors/blob/main/README.md) | [404](https://aipmandy.github.io/IPClaw-for-Seniors/) |
| [IPClaw-Speech](https://github.com/AIPMAndy/IPClaw-Speech) | [已读](https://github.com/AIPMAndy/IPClaw-Speech/blob/main/README.md) | [404](https://aipmandy.github.io/IPClaw-Speech/) |
| [IPClawForHealth](https://github.com/AIPMAndy/IPClawForHealth) | [已读](https://github.com/AIPMAndy/IPClawForHealth/blob/main/README.md) | [404](https://aipmandy.github.io/IPClawForHealth/) |
| [jobskill](https://github.com/AIPMAndy/jobskill) | [已读](https://github.com/AIPMAndy/jobskill/blob/main/README.md) | [404](https://aipmandy.github.io/jobskill/) |
| [KnowMe](https://github.com/AIPMAndy/KnowMe) | [已读](https://github.com/AIPMAndy/KnowMe/blob/main/README.md) | [404](https://aipmandy.github.io/KnowMe/) |
| [MDskill](https://github.com/AIPMAndy/MDskill) | [已读](https://github.com/AIPMAndy/MDskill/blob/main/README.md) | [404](https://aipmandy.github.io/MDskill/) |
| [MDtoAll](https://github.com/AIPMAndy/MDtoAll) | [已读](https://github.com/AIPMAndy/MDtoAll/blob/main/README.md) | [404](https://aipmandy.github.io/MDtoAll/) |
| [mindskill](https://github.com/AIPMAndy/mindskill) | [已读](https://github.com/AIPMAndy/mindskill/blob/main/README.md) | [404](https://aipmandy.github.io/mindskill/) |
| [obsidian-mdskill](https://github.com/AIPMAndy/obsidian-mdskill) | [已读](https://github.com/AIPMAndy/obsidian-mdskill/blob/main/README.md) | [404](https://aipmandy.github.io/obsidian-mdskill/) |
| [openclaw-doctor](https://github.com/AIPMAndy/openclaw-doctor) | [已读](https://github.com/AIPMAndy/openclaw-doctor/blob/main/README.md) | [404](https://aipmandy.github.io/openclaw-doctor/) |
| [PPTskill](https://github.com/AIPMAndy/PPTskill) | [已读](https://github.com/AIPMAndy/PPTskill/blob/main/README.md) | [404](https://aipmandy.github.io/PPTskill/) |
| [safeskill](https://github.com/AIPMAndy/safeskill) | [已读](https://github.com/AIPMAndy/safeskill/blob/main/README.md) | [404](https://aipmandy.github.io/safeskill/) |
| [soskill](https://github.com/AIPMAndy/soskill) | [已读](https://github.com/AIPMAndy/soskill/blob/main/README.md) | [404](https://aipmandy.github.io/soskill/) |
| [teach-rd-product-handbook](https://github.com/AIPMAndy/teach-rd-product-handbook) | [已读](https://github.com/AIPMAndy/teach-rd-product-handbook/blob/main/README.md) | [404](https://aipmandy.github.io/teach-rd-product-handbook/) |
| [wechat-explosive-article-skill](https://github.com/AIPMAndy/wechat-explosive-article-skill) | [已读](https://github.com/AIPMAndy/wechat-explosive-article-skill/blob/main/README.md) | [404](https://aipmandy.github.io/wechat-explosive-article-skill/) |
| [youzi-trading-skill](https://github.com/AIPMAndy/youzi-trading-skill) | [已读](https://github.com/AIPMAndy/youzi-trading-skill/blob/main/README.md) | [404](https://aipmandy.github.io/youzi-trading-skill/) |
| [FreeBuffett](https://github.com/AIPMAndy/FreeBuffett) | [已读](https://github.com/AIPMAndy/FreeBuffett/blob/main/README.md) | [404](https://aipmandy.github.io/FreeBuffett/) |
| [FreeSiteFactory](https://github.com/AIPMAndy/FreeSiteFactory) | [已读](https://github.com/AIPMAndy/FreeSiteFactory/blob/main/README.md) | [404](https://aipmandy.github.io/FreeSiteFactory/) |
| [Apple-Style-Video-Skill](https://github.com/AIPMAndy/Apple-Style-Video-Skill) | [已读](https://github.com/AIPMAndy/Apple-Style-Video-Skill/blob/main/README.md) | [Pages 404](https://aipmandy.github.io/Apple-Style-Video-Skill/) · [无部署](https://api.github.com/repos/AIPMAndy/Apple-Style-Video-Skill/deployments?per_page=5) |
| [FreeFootage](https://github.com/AIPMAndy/FreeFootage) | [已读](https://github.com/AIPMAndy/FreeFootage/blob/main/README.md) | [Pages 404](https://aipmandy.github.io/FreeFootage/) · [无部署](https://api.github.com/repos/AIPMAndy/FreeFootage/deployments?per_page=5) |

## 待核的候选

| 项目与源码 | README / 源文件 | 匿名页面响应 |
| --- | --- | --- |
| [andy-mao-strategy](https://github.com/AIPMAndy/andy-mao-strategy) | [已读](https://github.com/AIPMAndy/andy-mao-strategy/blob/main/README.md) | [503](https://aipmandy.github.io/andy-mao-strategy/) |
| [Andy-Photo-Skill](https://github.com/AIPMAndy/Andy-Photo-Skill) | [已读](https://github.com/AIPMAndy/Andy-Photo-Skill/blob/main/README.md) | [503](https://aipmandy.github.io/Andy-Photo-Skill/) |
| [andy-product-skill](https://github.com/AIPMAndy/andy-product-skill) | [已读](https://github.com/AIPMAndy/andy-product-skill/blob/main/README.md) | [503](https://aipmandy.github.io/andy-product-skill/) |

## 受访问限制的候选

本轮无此状态条目。
