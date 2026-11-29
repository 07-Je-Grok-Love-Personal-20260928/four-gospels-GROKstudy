# 经文出处审计：列出页面 <main> 中未被包成 .vr 的疑似出处（书卷名+数字、裸 章:节），以及未包好的 {{}} 出处（.vsx）。
import re, glob, os, sys, html as H, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build')); import vref
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs')
BN = '|'.join(sorted(vref.NAME, key=len, reverse=True))
PAT = re.compile(rf'(?:{BN})\s?\d+\s?[:：章篇]|(?<![\d.])\d{{1,3}}[:：]\d{{1,3}}(?![\d])')
inctl = []; bad = []; vsx_bad = 0; tot = 0; tiles = 0
for p in sorted(glob.glob(D + '/*.html')):
    h = open(p, encoding='utf-8').read(); fn = os.path.basename(p)
    s = h.find('<main'); e = h.rfind('</main>'); m = h[s:e]
    for x in re.findall(r'<span class="vsx">(.*?)</span>', m):
        if 'class="vr"' not in x: vsx_bad += 1; bad.append((fn, 'VSX', x))
    m = re.sub(r'(?s)<(b|small|span) class="noref">.*?</\1>', ' ', m)
    m = re.sub(r'(?s)<span class="vr im-kw"[^>]*><b>.*?</b><span>.*?</span></span>', '⟦T⟧', m)
    m = re.sub(r'(?s)<span class="vr im-t"[^>]*>.*?</span>', '⟦T⟧', m)
    m = re.sub(r'(?s)<span class="vr"[^>]*>.*?</span>', '⟦R⟧', m)
    m = re.sub(r'(?s)<small class="noref">.*?</small>', ' ', m)
    m = re.sub(r'(?s)<(script|style|svg)\b.*?</\1>', ' ', m)
    ctl = re.findall(r'(?s)<(a|button|label)\b[^>]*>(.*?)</\1>', m)
    for _, c in ctl:
        if PAT.search(H.unescape(re.sub(r'<[^>]+>', '', c))) and not re.sub(r'<[^>]+>', '', c).strip().startswith('▶'): inctl.append((fn, H.unescape(re.sub(r'<[^>]+>', '', c)).strip()[:40]))
    m = re.sub(r'(?s)<(a|button|label)\b[^>]*>.*?</\1>', ' ', m)
    m = re.sub(r'data-(ih|map)="[^"]*"', '', m)
    for a in re.finditer(r'data-i="([^"]*)"', m):
        pass
    txt = H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'data-i="[^"]*"', '', m)))
    for k in PAT.finditer(txt):
        bad.append((fn, txt[max(0, k.start()-18):k.end()+12].replace('\n', ' ')))
    tot += h.count('class="vr"'); tiles += h.count('class="vr im-')

print('vr spans', tot, '· imap ref tiles', tiles, '· unwrapped candidates', len(bad), '· vsx not wrapped', vsx_bad)
for b in bad: print(' ', b)
print('refs inside links/buttons (intentionally not popovers):', len(inctl))
for b in inctl: print('  ·', b)
json.dump({'vr': tot, 'unwrapped': bad, 'in_controls': inctl}, open(os.path.join(os.path.dirname(D), 'build', 'data', 'refaudit.json'), 'w'), ensure_ascii=False, indent=0)
