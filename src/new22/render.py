"""items.py → 문제 이미지(img/*.webp) + index.json + ../expl/n22.py  (playwright + KaTeX)"""
import os, sys, json, random, asyncio, io
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D); import items
CIRC = '①②③④⑤'
KJS = open(os.path.join(ROOT, 'site', 'lib', 'katex.min.js'), encoding='utf-8').read()
ARJ = open(os.path.join(ROOT, 'site', 'lib', 'auto-render.min.js'), encoding='utf-8').read()
KCSS = open(os.path.join(ROOT, 'src', 'katex.inline.css'), encoding='utf-8').read()
out, cnt = [], {}
for k, x in enumerate(items.I):
    key = {'행렬': 'm', '경우의 수': 'c'}[x['u']]; cnt[key] = cnt.get(key, 0) + 1; n = cnt[key]
    it = {'id': f'n22-{key}{n:02d}', 'unit': x['u'], 'num': n, 'stars': x['st'], 'q': x['q'], 's': x['s']}
    if 'c' in x:
        ch = sorted(x['c']); right = x['c'][0]; d = ch[1] - ch[0]
        if all(ch[i + 1] - ch[i] == d for i in range(4)):   # 등간격 보기면 정답 자리를 고르게 섞는다
            pos = random.Random(k * 7 + 3).randrange(5)
            if right - d * pos <= 0 and x['u'] == '경우의 수': pos = min(pos, (right - 1) // d)
            ch = [right + d * (j - pos) for j in range(5)]
        it.update(choice=True, ch=[str(v) for v in ch], answer=ch.index(right) + 1)
    else:
        it.update(choice=False, answer=x['a'])
    out.append(it)

def html(it):
    pts = 2 if it['stars'] == 1 else 3 if it['stars'] == 2 else 4
    ch = ''
    if it['choice']:
        ch = '<div class="ch">' + ''.join(f'<span>{CIRC[i]} ${v}$</span>' for i, v in enumerate(it['ch'])) + '</div>'
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{KCSS}
body{{margin:0;background:#fff}}#b{{width:540px;padding:14px 18px 18px;font-family:"Noto Serif CJK KR","Noto Serif CJK JP",serif;font-size:17px;line-height:1.9;color:#111;word-break:keep-all}}
.n{{font-family:"Noto Sans CJK KR",sans-serif;font-weight:900;font-size:24px;margin-right:6px}}
.ch{{display:grid;grid-template-columns:repeat(3,1fr);gap:4px 10px;margin-top:10px}} .katex{{font-size:1.05em}}</style>
<script>{KJS}</script><script>{ARJ}</script></head><body><div id="b"><span class="n">{it["num"]}.</span>{it["q"]} [{pts}점]{ch}</div>
<script>renderMathInElement(document.body,{{delimiters:[{{left:'$',right:'$',display:false}}]}})</script></body></html>'''

async def main():
    from playwright.async_api import async_playwright
    os.makedirs(os.path.join(D, 'img'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 580, 'height': 400}, device_scale_factor=1.08)
        for it in out:
            await pg.set_content(html(it)); await pg.wait_for_timeout(80)
            png = await pg.locator('#b').screenshot()
            Image.open(io.BytesIO(png)).convert('RGB').save(os.path.join(D, 'img', it['id'] + '.webp'), 'WEBP', quality=90, method=6)
        await b.close()
asyncio.run(main())
json.dump([{k: v for k, v in it.items() if k not in ('q', 's')} for it in out], open(os.path.join(D, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
L = ['"""ShrekMath 창작 문항(2022 개정 공통수학1 행렬·경우의 수) 해설 — src/new22/items.py 에서 자동 생성"""', 'E = {']
L += [f"{it['id']!r}: {it['s']!r}," for it in out] + ['}', 'A = {' + ', '.join(f"{it['id']!r}: {it['answer']}" for it in out) + '}',
      'U = {' + ', '.join(f"{it['id']!r}: {it['unit']!r}" for it in out) + '}']
open(os.path.join(ROOT, 'src', 'expl', 'n22.py'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(len(out), '문항')
