from pathlib import Path
import base64,mimetypes,re
base=Path(__file__).parent
html=(base/'index.html').read_text();css=(base/'style.css').read_text();js=(base/'app.js').read_text()
def uri(m):
 p=base/m.group(0);return 'data:'+mimetypes.guess_type(p)[0]+';base64,'+base64.b64encode(p.read_bytes()).decode()
html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>').replace('<script src="app.js" defer></script>','').replace('</body>','<script>'+js+'</script></body>')
html=re.sub(r'assets/[a-z]+\.(?:webp|svg)',uri,html)
(base/'preview.html').write_text(html)
