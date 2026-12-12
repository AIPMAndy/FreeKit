"""A task page contains a real example, an editorial walkthrough and an exit to the complete tool."""
LESSONS = {
    'image': {
        'slug': 'compress-image', 'product': 'FreePhoto',
        'link': ('图片怎么压小', 'Reduce image size'),
        'title': ('如何压缩图片，保留清晰度', 'Compress images without losing the details'),
        'intro': ('先用同一张照片比较 JPG 和 PNG 的大小，再为自己的图片选尺寸和格式。', 'Compare the same photo as JPG and PNG, then choose the right dimensions and format for your image.'),
        'steps': [
            ('先看图片要放在哪里', 'Start with the destination', '如果网页只显示 800 像素宽的图，可以先试 1600 像素宽的副本，再用手机检查细节。保留原图，方便重新导出。', 'For an image displayed at 800 pixels wide, try a 1600-pixel copy and check the details on your phone. Keep the original for future exports.'),
            ('照片和截图分开选', 'Match the format to the content', '照片可以先试 JPG。带细线、文字或透明背景的图，先用 PNG 对比。上面的样图会在浏览器里重新编码，显示实际文件大小。', 'Try JPG for photographs. For small text, thin lines or transparency, compare with PNG. The example uses your browser to encode both files and report their actual sizes.'),
            ('放大检查边缘', 'Inspect the edges', '打开导出的副本，按原始比例看文字边缘和天空渐变。若有明显色块，先提高质量，再考虑减小尺寸。', 'Open the exported copy at full size. Check text edges and skies for artifacts. If you see blocks, increase quality before reducing dimensions again.'),
        ],
    },
    'redact': {
        'slug':'redact-screenshot','product':'FreeRedact',
        'link':('截图安全打码', 'Redact a screenshot'),
        'title':('发截图前，怎样遮住隐私', 'Hide private details in a screenshot'),
        'intro':('拖动示例里的遮挡条，看看哪些字符还露在外面。用实心遮挡处理副本，再检查最终导出的图片。', 'Move the sample mask to see what still shows. Cover sensitive details with a solid block and check the exported copy.'),
        'steps':[
            ('第一遍找文字', 'First scan for text', '从四个角开始，检查头像旁的姓名、浏览器标签、地址栏、通知横幅和工单号。画面边缘最容易漏。', 'Start in the corners. Look for names beside avatars, browser tabs, addresses, notifications and ticket numbers. Pay particular attention to the edges.'),
            ('第二遍看图形', 'Then check visual identifiers', '二维码、条形码和照片也可能透露身份。裁掉无关区域，给要保留的位置加不透明遮挡，四边留余量。', 'Photographs, QR codes and barcodes may identify someone too. Crop unrelated areas and leave room around all four sides of each opaque mask.'),
            ('重新打开导出文件', 'Reopen the exported file', '只分享已经合并为单层的副本。放大检查遮挡边缘，确认选中的是处理后的版本。这里的滑块只演示覆盖范围。', 'Share the flattened copy. Inspect the edges at full size and check that you selected the edited version. The slider here only demonstrates coverage.'),
        ],
    },
    'jsonl': {
        'slug':'validate-jsonl','product':'FreeJSONL',
        'link':('定位 JSONL 错行','Find JSONL errors'),
        'title':('快速定位 JSONL 错误行', 'Find the broken line in a JSONL file'),
        'intro':('试着删除第二行右括号前的逗号。浏览器会逐行检查 JSON 语法，示例文本不会上传。', 'Remove the trailing comma on line two. Each line is parsed locally in your browser. Sample text stays on your device.'),
        'steps':[
            ('每行一个值', 'One value per line', '把每条记录单独放在一行。两行之间用换行符隔开，不需要额外加逗号，也不需要在外面套一对方括号。', 'Put each record on its own line. Separate records with a newline, without a comma between lines or brackets around the file.'),
            ('从首个错误开始', 'Fix the first error first', '检查结尾多出来的逗号、漏掉的双引号，以及意外的空行。粘贴多行文本时，字符串里的换行要写成转义形式。', 'Look for a trailing comma, a missing double quote or an empty line. Escape line breaks inside a string so they do not split the record.'),
            ('再检查字段和数量', 'Check the fields and record count', '通过语法检查只代表能解析。导入前仍要核对必填字段、类型和记录总数。处理文件时打开完整工具。', 'A successful parse does not validate your data model. Before import, check required fields, types and the record count. Use the full tool to handle files.'),
        ],
    },
}
