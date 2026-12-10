"""Genera las páginas legales de aicreadores.com/legal a partir de los textos en markdown."""
# Uso: python3 .legal/build.py  (vuelve a generar /legal a partir de los .md de esta carpeta)
import re, sys, html, pathlib, markdown
ROOT = pathlib.Path(__file__).resolve().parent.parent; SRC = ROOT / '.legal'; OUT = ROOT
DOCS = [('terminos-ai-store', 'Para dueños de tienda'), ('terminos-realestate', 'Para inmobiliarias'), ('privacidad', 'Para todos'), ('uso-aceptable', 'Para tiendas e inmobiliarias'), ('compradores', 'Para compradores'), ('visitantes-realestate', 'Para visitantes de inmobiliarias')]
splash_css = open(ROOT / 'index.html').read()
css = splash_css[splash_css.index('<style id="ldcss">'):splash_css.index('</style>', splash_css.index('<style id="ldcss">')) + 8].replace('img/logo-ai.png', '/img/logo-ai.png')
ld = splash_css[splash_css.index('<div id="ld"'):splash_css.index('</script>', splash_css.index('<div id="ld"')) + 9].replace('src="img/logo-ai.png"', 'src="/img/logo-ai.png"')
STYLE = '''<style>
:root{color-scheme:dark;--bg:#01062A;--bg2:#050C36;--card:#0A1345;--line:#1C2A6B;--ink:#F4F6FF;--mute:#A9B4DD;--cyan:#00E5FF;--grad:linear-gradient(90deg,#00E5FF,#2F6BFF 28%,#8A2BFF 52%,#FF1FD1 74%,#FF7A18)}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:90px}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.7 Inter,system-ui,sans-serif}
a{color:var(--cyan)}
.nav{position:sticky;top:0;z-index:20;background:rgba(1,6,42,.86);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.nav .in{max-width:1180px;margin:0 auto;padding:12px max(5vw,18px);display:flex;align-items:center;gap:16px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);text-decoration:none;font:800 16px Montserrat,sans-serif;letter-spacing:.04em}
.brand img{width:36px;height:36px}.brand b{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.nav .sp{margin-left:auto;display:flex;gap:8px}
.btn{display:inline-flex;align-items:center;min-height:42px;padding:0 18px;border-radius:999px;font:700 14px Inter,sans-serif;text-decoration:none;color:var(--ink);border:1.5px solid rgba(169,180,221,.35)}
.btn:hover{border-color:var(--cyan)}
.hero{padding:clamp(40px,7vw,80px) max(5vw,18px) 24px;max-width:1180px;margin:0 auto}
.kick{display:inline-flex;align-items:center;gap:8px;color:var(--cyan);font:700 13px Inter,sans-serif;text-transform:uppercase;letter-spacing:.12em}
.kick i{width:22px;height:2px;background:var(--grad)}
h1{font:900 clamp(32px,5vw,54px)/1.08 Montserrat,sans-serif;margin:14px 0 12px;letter-spacing:-.02em}
.lead{color:var(--mute);font-size:clamp(16px,1.5vw,19px);max-width:62ch;margin:0}
.grid{max-width:1180px;margin:0 auto;padding:0 max(5vw,18px) 80px;display:grid;grid-template-columns:260px minmax(0,1fr);gap:48px;align-items:start}
.toc{position:sticky;top:90px;padding:18px;border:1px solid var(--line);border-radius:18px;background:var(--bg2);font-size:14px}
.toc summary{list-style:none;cursor:pointer}.toc summary::-webkit-details-marker{display:none}.toc b{display:block;font:800 13px Montserrat,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin-bottom:8px}
.toc ol{list-style:none;margin:0;padding:0;display:grid;gap:2px;max-height:calc(100vh - 220px);overflow:auto}
.toc a{display:block;padding:6px 8px;border-radius:8px;color:var(--ink);text-decoration:none;opacity:.82}
.toc a:hover{background:rgba(255,255,255,.05);opacity:1}
.doc{max-width:760px}
.doc>p:first-child{display:inline-block;padding:6px 14px;border-radius:999px;background:rgba(0,229,255,.1);color:var(--cyan);font-size:14px}
.doc h2{font:800 clamp(21px,2.4vw,26px)/1.25 Montserrat,sans-serif;margin:44px 0 12px;padding-top:6px}
.doc h3{font:700 18px Montserrat,sans-serif;margin:26px 0 8px;color:#DCE2FA}
.doc p,.doc li{color:#D6DCF5}.doc strong{color:#fff}
.doc ul,.doc ol{padding-left:22px}.doc li{margin:6px 0}
.doc h2:first-of-type+ul,.doc h2:first-of-type+p+ul{padding:18px 22px 18px 38px;border-radius:18px;background:linear-gradient(135deg,rgba(0,229,255,.08),rgba(255,31,209,.06));border:1px solid rgba(0,229,255,.25)}
.tw{overflow-x:auto;margin:16px 0;border:1px solid var(--line);border-radius:14px}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{padding:12px 14px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--card);font-weight:700}tr:last-child td{border-bottom:0}
.others{margin-top:56px;padding-top:28px;border-top:1px solid var(--line)}
.others h2{margin-top:0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.card{display:block;padding:18px;border-radius:16px;background:var(--card);border:1px solid var(--line);color:var(--ink);text-decoration:none}
.card:hover{border-color:var(--cyan)}.card small{display:block;color:var(--mute);margin-top:4px}
footer{border-top:1px solid var(--line);padding:28px max(5vw,18px) 40px;color:var(--mute);font-size:14px;text-align:center}
@media (max-width:900px){.grid{grid-template-columns:1fr;gap:20px}.toc{position:static}.toc ol{max-height:none}.nav .sp .lg{display:none}.toc summary b{margin:0;display:flex;justify-content:space-between}.toc summary b::after{content:'Ver';color:var(--cyan);text-transform:none;letter-spacing:0}.toc details[open] summary b::after{content:'Cerrar'}.toc details[open] ol{margin-top:8px}.brand{font-size:14px}}
@media print{.nav,.toc,#ld,.others{display:none}body{background:#fff;color:#000}.doc p,.doc li,.doc strong,h1,.doc h2,.doc h3{color:#000}.grid{display:block}}
</style>'''
def slug(t):
    t = re.sub(r'<[^>]+>', '', t).lower()
    t = t.translate(str.maketrans('áéíóúñü', 'aeiounu'))
    s = re.sub(r'[^a-z0-9]+', '-', t).strip('-')
    return ('s' + s) if s[:1].isdigit() else s
def page(name, aud, meta, body, docs):
    toc = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))
    others = ''.join(f'<a class="card" href="/legal/{n}"><b>{html.escape(t)}</b><small>{html.escape(a)}</small></a>' for n, t, a in docs if n != name)
    title = html.escape(meta['title'])
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
{css}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · AI Creadores</title>
<meta name="description" content="{html.escape(meta['lead'])}">
<meta name="theme-color" content="#01062A">
<link rel="canonical" href="https://aicreadores.com/legal/{name}">
<meta property="og:title" content="{title} · AI Creadores">
<meta property="og:description" content="{html.escape(meta['lead'])}">
<meta property="og:image" content="https://aicreadores.com/img/og-image.jpg?v=2">
<link rel="icon" href="/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800;900&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
{STYLE}
</head>
<body>
{ld}
<header class="nav"><div class="in"><a class="brand" href="/"><img src="/img/logo-ai.png" alt="AI Creadores"><span><b>AI</b> CREADORES</span></a>
<div class="sp"><a class="btn lg" href="/legal">Documentos legales</a><a class="btn" href="/">Inicio</a></div></div></header>
<section class="hero"><span class="kick"><i></i>{html.escape(aud)}</span><h1>{title}</h1><p class="lead">{html.escape(meta['lead'])}</p></section>
<div class="grid">
<nav class="toc" aria-label="Contenido"><details open><summary><b>Contenido</b></summary><ol>{toc}</ol></details></nav>
<script>if(innerWidth<900)document.querySelector('.toc details').removeAttribute('open')</script>
<article class="doc">
{body}
<section class="others"><h2>Otros documentos</h2><div class="cards">{others}</div></section>
</article>
</div>
<footer>© 2026 AI Creadores · Tegucigalpa, Honduras · <a href="mailto:hola@aicreadores.com">hola@aicreadores.com</a></footer>
</body>
</html>
'''
docs = []
built = {}
for name, aud in DOCS:
    raw = (SRC / f'{name}.md').read_text()
    m = re.match(r'---\n(.*?)\n---\n', raw, re.S)
    meta = dict(l.split(': ', 1) for l in m.group(1).splitlines())
    body = markdown.markdown(raw[m.end():], extensions=['tables'])
    body = re.sub(r'<h2>(.*?)</h2>', lambda x: f'<h2 id="{slug(x.group(1))}">{x.group(1)}</h2>', body)
    body = re.sub(r'<h3>(.*?)</h3>', lambda x: f'<h3 id="{slug(x.group(1))}">{x.group(1)}</h3>', body)
    body = body.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')
    docs.append((name, meta['title'], aud)); built[name] = (aud, meta, body)
(OUT / 'legal').mkdir(parents=True, exist_ok=True)
for name, (aud, meta, body) in built.items():
    (OUT / 'legal' / f'{name}.html').write_text(page(name, aud, meta, body, docs))
# Página índice
cards = ''.join(f'<a class="card" href="/legal/{n}"><b>{html.escape(t)}</b><small>{html.escape(a)}</small></a>' for n, t, a in docs)
idx_body = f'<p>Actualizado el 10 de diciembre de 2026</p><h2 id="documentos">Documentos</h2><div class="cards">{cards}</div><h2 id="contacto">¿Dudas?</h2><p>Escríbenos a <a href="mailto:hola@aicreadores.com">hola@aicreadores.com</a>. Respondemos en horario hábil de Honduras.</p>'
idx = page('index', 'Legal', {'title': 'Documentos legales', 'lead': 'Las reglas claras de AI Creadores, AI Store y AI Store Real Estate: términos, privacidad, uso aceptable y avisos para compradores y visitantes.'}, idx_body, [])
idx = idx.replace('<section class="others"><h2>Otros documentos</h2><div class="cards"></div></section>', '').replace('https://aicreadores.com/legal/index', 'https://aicreadores.com/legal')
(OUT / 'legal' / 'index.html').write_text(idx)
print('ok', [d[0] for d in docs])
