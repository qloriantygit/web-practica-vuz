from pathlib import Path
from playwright.sync_api import sync_playwright
import mimetypes
ROOT=Path(__file__).resolve().parents[2]
def setup(p):
 b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox']);return b
def page_for(b,root=ROOT,w=1440,h=900):
 page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
 import re
 html=(root/'index.html').read_text();css=(root/'css/app.css').read_text()
 def inline(m):
  content=(root/'css'/m[1]).read_text()
  return '@layer '+m[2]+' {\n'+content+'\n}' if m[2] else content
 css=re.sub(r"@import url\(['\"]\./([^'\"]+)['\"]\)(?: layer\(([^)]+)\))?;",inline,css)
 html=html.replace('<link rel="stylesheet" href="./css/app.css">','<style>'+css+'</style>').replace('<script type="module" src="./js/app.js"></script>','<script type="module">'+(root/'js/app.js').read_text()+'</script>')
 page.set_content(html,wait_until='load');page.wait_for_timeout(250);return page

