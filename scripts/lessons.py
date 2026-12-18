"""A task page contains a real example, an editorial walkthrough and an exit to the complete tool."""
LESSONS = {
    'image': {
        'slug': 'compress-image', 'product': 'FreePhoto',
        'link': ('在线压缩图片', 'Compress an image'),
        'title': ('在线压缩图片 2026：本机压缩、改尺寸与转格式', 'Compress an Image Online 2026: Resize and Convert Locally'),
        'intro': ('在本机压缩一张照片，拖动分界线看细节。图片不会上传，原图保持不变。', 'Compare the details and save a copy. Your photo stays on this device and the original stays intact.'),
        'short': ('在本机压缩图片、改尺寸或转格式：不上传、不注册，原图保持不变，可先拖动分界线对比再下载。', 'Compress, resize or convert an image locally with no upload and no signup. Keep the original and compare the result before saving.'),
        'faq': [
            (('压缩图片会明显降低画质吗？', 'Will compressing an image hurt its quality?'),
             ('会重新编码，但可以先调整质量和尺寸，再放大检查导出副本的边缘与渐变。保留原图，方便随时换参数重新导出。', 'The image is re-encoded, but you can tune quality and size first, then inspect edges and gradients in the exported copy at full size. Keep the original so you can export again.')),
            (('图片会被上传到服务器吗？', 'Is my image uploaded to a server?'),
             ('不会。压缩、改尺寸和转格式都在当前浏览器中完成，文件留在本机。', 'No. Compression, resizing and format conversion run in your browser, and the file stays on your device.')),
            (('支持哪些图片格式？', 'Which image formats are supported?'),
             ('常见 JPG、PNG、WebP 可在浏览器支持范围内导出；具体按钮以页面显示为准，透明背景建议优先试 PNG 或 WebP。', 'Common formats such as JPG, PNG and WebP can be exported within browser support. Check the buttons shown on the page; try PNG or WebP when you need transparency.')),
        ],
        'steps': [
            ('先看图片要放在哪里', 'Start with the destination', '如果网页只显示 800 像素宽的图，可以先试 1600 像素宽的副本，再用手机检查细节。保留原图，方便重新导出。', 'For an image displayed at 800 pixels wide, try a 1600-pixel copy and check the details on your phone. Keep the original for future exports.'),
            ('照片和截图分开选', 'Match the format to the content', '照片可以先试 JPG。文字、细线或透明背景可以试 PNG。重新编码也可能让文件变大，请按实测大小选择。', 'Try JPG for photos and PNG for small type, fine lines or transparency. Re-encoding can produce a larger file. Check the actual sizes before saving.'),
            ('放大检查边缘', 'Inspect the edges', '打开导出的副本，按原始比例看文字边缘和天空渐变。若有明显色块，先提高质量，再考虑减小尺寸。', 'Open the exported copy at full size. Check text edges and skies for artifacts. If you see blocks, increase quality before reducing dimensions again.'),
        ],
    },
    'redact': {
        'slug':'redact-screenshot','product':'FreeRedact',
        'link':('截图安全打码', 'Redact a screenshot'),
        'title':('截图打码 2026：发图前用实心遮挡隐私信息', 'Redact a Screenshot 2026: Hide Private Details with Solid Blocks'),
        'intro':('拖动示例里的遮挡条，看看哪些字符还露在外面。用实心遮挡处理副本，再检查最终导出的图片。', 'Move the sample mask to see what still shows. Cover sensitive details with a solid block and check the exported copy.'),
        'short':('在浏览器里给截图加实心遮挡并导出 PNG：图片不上传，适合发群、提工单或在社媒发布前遮挡姓名、手机号和工单号。', 'Add solid blocks to a screenshot and export a PNG in your browser. Nothing is uploaded, making it useful before posting to chats, tickets or social media.'),
        'faq': [
            (('打码后的截图还能还原吗？', 'Can a redacted screenshot be reversed?'),
             ('页面导出的是已经压平遮挡的图片，但前提是遮挡区域覆盖完整。请放大检查每个角落，不要用模糊或半透明色块代替实心遮挡。', 'The page exports a flattened image, provided the blocks fully cover the sensitive areas. Inspect every corner at full size and avoid blur or translucent blocks.')),
            (('截图会上传吗？', 'Is my screenshot uploaded?'),
             ('不会。遮挡和导出都在当前浏览器完成，截图留在本机。', 'No. Redaction and export run in your browser and the screenshot stays on your device.')),
            (('适合哪些场景？', 'When should I use it?'),
             ('发群聊、提交工单、发社交媒体或写教程前，用来遮住真实姓名、手机号、地址、订单号和内部工单号。', 'Use it before posting to chats, support tickets, social media or tutorials to cover real names, phone numbers, addresses, order IDs and internal ticket numbers.')),
        ],
        'steps':[
            ('第一遍找文字', 'First scan for text', '从四个角开始，检查头像旁的姓名、浏览器标签、地址栏、通知横幅和工单号。画面边缘最容易漏。', 'Start in the corners. Look for names beside avatars, browser tabs, addresses, notifications and ticket numbers. Pay particular attention to the edges.'),
            ('第二遍看图形', 'Then check visual identifiers', '二维码、条形码和照片也可能透露身份。裁掉无关区域，给要保留的位置加不透明遮挡，四边留余量。', 'Photographs, QR codes and barcodes may identify someone too. Crop unrelated areas and leave room around all four sides of each opaque mask.'),
            ('重新打开导出文件', 'Reopen the exported file', '只分享已经合并为单层的副本。放大检查遮挡边缘，确认选中的是处理后的版本。这里的滑块只演示覆盖范围。', 'Share the flattened copy. Inspect the edges at full size and check that you selected the edited version. The slider here only demonstrates coverage.'),
        ],
    },
    'jsonl': {
        'slug':'validate-jsonl','product':'FreeJSONL',
        'link':('定位 JSONL 错行','Find JSONL errors'),
        'title':('JSONL 校验 2026：快速定位语法错误行', 'Validate JSONL 2026: Find the Broken Line Fast'),
        'intro':('试着删除第二行右括号前的逗号。浏览器会逐行检查 JSON 语法，示例文本不会上传。', 'Remove the trailing comma on line two. Each line is parsed locally in your browser. Sample text stays on your device.'),
        'short':('粘贴或选择 JSONL 文件，逐行检查 JSON 语法并定位出错行号：数据只在浏览器本机校验，不上传、不需要注册。', 'Paste or choose a JSONL file to validate each line and locate syntax errors by line number. Data is checked locally in your browser with no upload or signup.'),
        'faq': [
            (('JSONL 和 JSON 有什么区别？', 'How is JSONL different from JSON?'),
             ('JSONL 每行是一个独立的 JSON 值，行与行之间用换行分隔，不需要外层数组括号，也不要在行尾加逗号。', 'JSONL stores one independent JSON value per line, separated by newlines, without outer square brackets or trailing commas.')),
            (('文件会上传吗？', 'Is my file uploaded?'),
             ('不会。校验在当前浏览器本地完成，粘贴的文本或选择的文件不会上传。', 'No. Validation runs locally in your browser; pasted text and selected files are not uploaded.')),
            (('校验通过就代表数据能直接导入吗？', 'Does a passing check mean my data is ready to import?'),
             ('只代表 JSON 语法能解析。导入前还要核对必填字段、字段类型和记录总数是否符合目标系统的要求。', 'It only means each line parses as JSON. Before importing, check required fields, types and the record count against your target system.')),
        ],
        'steps':[
            ('每行一个值', 'One value per line', '把每条记录单独放在一行。两行之间用换行符隔开，不需要额外加逗号，也不需要在外面套一对方括号。', 'Put each record on its own line. Separate records with a newline, without a comma between lines or brackets around the file.'),
            ('从首个错误开始', 'Fix the first error first', '检查结尾多出来的逗号、漏掉的双引号，以及意外的空行。粘贴多行文本时，字符串里的换行要写成转义形式。', 'Look for a trailing comma, a missing double quote or an empty line. Escape line breaks inside a string so they do not split the record.'),
            ('再检查字段和数量', 'Check the fields and record count', '通过语法检查只代表能解析。导入前仍要核对必填字段、类型和记录总数。处理文件时打开完整工具。', 'A successful parse does not validate your data model. Before import, check required fields, types and the record count. Use the full tool to handle files.'),
        ],
    },
}
