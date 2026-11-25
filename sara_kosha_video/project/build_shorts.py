# shorts.html = shared component CSS from index.html + shorts-specific markup/CSS
src = open('index.html').read()
css = src[src.index('<style>'):src.index('</style>') + 8]
body = open('shorts_body.html').read()
open('shorts.html', 'w').write('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<title>SARA AI Shorts</title>\n' + css + '\n</head>\n<body>\n' + body + '\n</body>\n</html>\n')
