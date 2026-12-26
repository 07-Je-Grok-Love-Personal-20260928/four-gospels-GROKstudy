# -*- coding: utf-8 -*-
import json, re, html as H
from rcuv import verses
CCI = "/workspace/cci"
VER = "v2.6.0"; DATE = "2026-12-26"; ASSET_V = "20261226a"
def strip(t): return re.sub(r'\^\d+', '', t)
_c = json.load(open(f"{CCI}/creeds.json")); _h = json.load(open(f"{CCI}/heidelberg.json"))
_b = json.load(open(f"{CCI}/belgic.json")); _d = json.load(open(f"{CCI}/dort.json"))
HCQ = {q['q']: dict(q, ld=l['number'], url=l.get('url', _h['url'])) for l in _h['lordsdays'] for q in l['questions']}
BCA = {a['number']: a for a in _b['articles']}
DH = {1: _d['heads'][0], 2: _d['heads'][1], 3: _d['heads'][2], 4: _d['heads'][2], 5: _d['heads'][3]}
DLAB = {1: "第一项教义", 2: "第二项教义", 3: "第三、四项教义", 4: "第三、四项教义", 5: "第五项教义"}
CREEDS = _c
QUOTES = []   # (source_key, text) for verification
def bc_body(n): return strip(BCA[n]['text']).split('\n\n- ')[0].strip()
def dort_art(h, n):
    for a in DH[h]['articles']:
        if a['number'] == n: return a
    raise KeyError((h, n))
def dort_body(h, n): return strip(dort_art(h, n)['text']).split('\n\n- ')[0].strip()
def esc(s): return H.escape(s, quote=True)

def cq(item, compact=False):
    """返回逐字引文块（来自 ccifellowship.org）。item: ('hc',n[,excerpt]) / ('bc',n[,excerpt]) / ('dort',head,n[,excerpt])"""
    kind = item[0]
    if kind == 'hc':
        n = item[1]; q = HCQ[n]; full = strip(q['answer']); qq = strip(q['question'])
        ex = item[2] if len(item) > 2 else None
        label = f"海德堡要理问答 第{n}问（主日{q['ld']}）"; url = q['url']
        body = ex or full
        if ex: assert ex in full, ("HC", n, ex)
        QUOTES.append(('hc', n, body)); QUOTES.append(('hcq', n, qq))
        inner = f'<p class="q">{esc(qq)}</p><p class="a">{esc(body)}</p>'
        cls = "hc"
    elif kind == 'bc':
        n = item[1]; a = BCA[n]; full = bc_body(n); ex = item[2] if len(item) > 2 else None
        if ex: assert ex in full, ("BC", n, ex)
        body = ex or full; label = f"比利时信条 {a['title']}"; url = a['url']
        QUOTES.append(('bc', n, body)); inner = "".join(f'<p>{esc(p)}</p>' for p in body.split('\n\n') if p.strip()); cls = "bc"
    else:
        h, n = item[1], item[2]; a = dort_art(h, n); full = dort_body(h, n); ex = item[3] if len(item) > 3 else None
        if ex: assert ex in full, ("DORT", h, n, ex)
        body = ex or full; label = f"多特信经 {DLAB[h]} {a['title']}"; url = a['url']
        QUOTES.append(('dort', (h, n), body)); inner = "".join(f'<p>{esc(p)}</p>' for p in body.split('\n\n') if p.strip()); cls = "dt"
    part = "（节录）" if len(item) > (3 if kind == 'dort' else 2) else ""
    return (f'<blockquote class="cci {cls}" data-cci="{kind}"><div class="cci-h"><span class="tag">{"📘" if cls=="hc" else "📗" if cls=="bc" else "📕"} {esc(label)}{part}</span>'
            f'<a href="{url}" target="_blank" rel="noopener">CCI 原文 ↗</a></div>{inner}</blockquote>')

VCACHE = {}
def vtext(ref):
    if ref in VCACHE: return VCACHE[ref]
    t = None
    m = re.match(r'^(\D+?)(\d+):(\d+)(?:-(\d+))?$', ref)
    if m:
        try: t = verses(ref)
        except Exception as e: print("VERSE FAIL", ref, e); t = None
    VCACHE[ref] = t; return t

def md(s):
    s = esc(s).replace("&quot;", "\"")
    def vref(m):
        r = H.unescape(m.group(1)); t = vtext(r)
        return f'<span class="vsx">{esc(r)}</span>'
    s = re.sub(r'\{\{(.+?)\}\}', vref, s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b class="key">\1</b>', s)
    s = re.sub(r'!!(.+?)!!', r'<span class="hard">\1</span>', s)
    s = re.sub(r'==(.+?)==', r'<span class="cov">\1</span>', s)
    s = re.sub(r'\[\[(.+?)\]\]', r'<span class="term">\1</span>', s)
    s = re.sub(r'\^\^(.+?)\^\^', r'<strong class="chr">\1</strong>', s)
    s = re.sub(r'@@(.+?)@@', r'<span class="mem">\1</span>', s)
    s = re.sub(r'\+\+(.+?)\+\+', r'<span class="appl">\1</span>', s)
    s = re.sub(r'~~(.+?)~~', r'<s class="wrong">\1</s>', s)
    def _mlink(m):
        u = H.unescape(m.group(2))
        ext = ' target="_blank" rel="noopener"' if u.startswith("http") else ""
        return f'<a href="{esc(u)}"{ext}>{m.group(1)}</a>'
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', _mlink, s)
    return s

def verse_card(ref, cls=""):
    t = vtext(ref); assert t, ref
    return f'<figure class="kv {cls}"><blockquote>{esc(t)}</blockquote><figcaption>— <span class="vsx">{esc(ref)}</span> · 和合本修订版</figcaption></figure>'

# v2.6.0：参考 whole-bible-study-continental-GROKstudy 的分组编号下拉导航体系
NAV_GROUPS = [
    ("①", "✝️", "四福音", [
        ("1.1", "index.html", "✝️", "四福音书", "四幅肖像 · 一位基督 · 圣约成全"),
        ("1.2", "bible.html", "📖", "圣经与圣约", "救赎历史 · 三约六约 · 神国已然未然"),
        ("1.3", "history.html", "⏳", "历史 · 文化", "两约之间 · 年代轴 · 文化区域 · 史料"),
        ("1.4", "maps.html", "🗺️", "地理 · 地图", "巴勒斯坦 · 耶路撒冷 · 实景底图"),
    ]),
    ("②", "📚", "四卷深读", [
        ("2.1", "matthew.html", "👑", "马太福音", "大卫子孙 · 天国君王 · 28章导读"),
        ("2.2", "mark.html", "🦁", "马可福音", "受苦仆人 · 立刻舍命 · 16章导读"),
        ("2.3", "luke.html", "🕊️", "路加福音", "万人救主 · 寻找失丧 · 24章导读"),
        ("2.4", "john.html", "🦅", "约翰福音", "太初有道 · 七神迹七我是 · 21章导读"),
    ]),
    ("③", "🔗", "对照 · 专题", [
        ("3.1", "synoptic.html", "🔗", "对观 · 受难周", "对观问题 · 平行对照 · 比喻神迹总表"),
        ("3.2", "topics.html", "⛰️", "核心专题", "登山宝训 · 弥赛亚应验 · 橄榄山末世观"),
    ]),
    ("④", "⛪", "教义 · 信经", [
        ("4.1", "doctrine.html", "⛪", "十大教义", "基督位格工作 · 救恩 · 争议经文"),
        ("4.2", "creeds.html", "📜", "三大信经", "干净背诵版 · 深度对比 · 为何有三份"),
    ]),
    ("⑤", "🧠", "记忆 · 影音", [
        ("5.1", "memory.html", "🧠", "记忆 · 自测", "口诀 · 闪卡 · 钥节填空 · 错题本"),
        ("5.2", "media.html", "🎬", "视频 · 动画", "十幕动画 · 中文导读 · 改革宗对照"),
    ]),
    ("⑥", "🧭", "导览 · 来源", [
        ("6.1", "guide.html", "🧭", "阅读导览", "七步学习路线 · 思维导图 · 使用说明"),
        ("6.2", "sources.html", "📚", "来源 · 校验", "逐字校验 · 资料来源 · 版本记录"),
    ]),
]

NAV = [(fn, ic, t) for _, _, _, items in NAV_GROUPS for _, fn, ic, t, _ in items]
NAV_META = {fn: (gn, pn, ic, t, sub) for gn, _, _, items in NAV_GROUPS for pn, fn, ic, t, sub in items}

CN = "一二三四五六七八九十"
def cnum(n): return CN[n-1] if n <= 10 else ("十" + CN[n-11] if n < 20 else str(n))

def number_body(body):
    """v2.6.0：三级同步编号（h2: 一、 / h3: 1. / h4: 1.1），与左侧目录完全一致。"""
    c2 = [0]; c3 = [0]; c4 = [0]; aid = [0]
    def _rep(m):
        lv = int(m.group(1))
        attrs = m.group(2)
        txt = m.group(3)
        if 'id="' not in attrs:
            aid[0] += 1
            attrs = f' id="h{lv}-{aid[0]}"' + attrs
        # 去掉已有手工编号避免重复
        txt = re.sub(r'^<span class="hn">.*?</span>', '', txt)
        if lv == 2:
            c2[0] += 1; c3[0] = 0; c4[0] = 0
            txt = re.sub(r'^[一二三四五六七八九十]+、\s*', '', txt)
            num = f"{cnum(c2[0])}、"
        elif lv == 3:
            c3[0] += 1; c4[0] = 0
            txt = re.sub(r'^\d+\.\s*', '', txt)
            num = f"{c3[0]}."
        else:
            c4[0] += 1
            txt = re.sub(r'^\d+(?:\.\d+)?[\.、]\s*', '', txt)
            num = f"{c3[0] or 1}.{c4[0]}"
        return f'<h{lv}{attrs}><span class="hn">{num}</span>{txt}</h{lv}>'
    return re.sub(r'<h([234])([^>]*)>(.*?)</h\1>', _rep, body, flags=re.S)

def toc_from(body):
    items = re.findall(r'<h([234])[^>]*\bid="([^"]+)"[^>]*>(.*?)</h\1>', body, flags=re.S)
    tree = []
    for lv, i, t in items:
        num = ""
        m = re.match(r'<span class="hn">(.*?)</span>', t)
        if m: num = m.group(1); t = t[m.end():]
        txt = re.sub(r'<[^>]+>', '', t).strip()
        node = {"lv": int(lv), "id": i, "t": txt, "n": num, "c": []}
        if node["lv"] == 2 or not tree: tree.append(node)
        elif node["lv"] == 3: tree[-1]["c"].append(node)
        else:
            par = tree[-1]["c"][-1] if tree[-1]["c"] else tree[-1]
            par["c"].append(node)
    def render(nodes, depth):
        out = []
        for k, nd in enumerate(nodes, 1):
            num = nd["n"] or (f"{k}." if depth == 2 else "·")
            has = bool(nd["c"])
            tg = f'<button type="button" class="tg" aria-label="展开/折叠" aria-expanded="{"true" if depth==1 else "false"}"></button>' if has else '<span class="tg0"></span>'
            sub = f'<ol class="lv{depth+1}">{render(nd["c"], depth+1)}</ol>' if has else ""
            cls = f'l{depth}' + (' has' if has else '') + ('' if depth == 1 or not has else ' shut')
            out.append(f'<li class="{cls}"><div class="tcr">{tg}<a href="#{nd["id"]}" class="t{depth+1}"><span class="tn">{esc(num)}</span><span class="tt">{esc(nd["t"])}</span></a></div>{sub}</li>')
        return "".join(out)
    return f'<ol class="toc-l lv1">{render(tree, 1)}</ol>'

def _render_nav(fn):
    desktop = []
    mobile = []
    for gn, gi, gname, items in NAV_GROUPS:
        is_on = any(h == fn for _, h, _, _, _ in items)
        links = []
        mlinks = []
        for pn, h, ic, t, sub in items:
            ac = ' class="on"' if h == fn else ''
            links.append(f'<a href="{h}"{ac}><span class="pn">{pn}</span><span class="pt">{ic} {esc(t)}</span><small>{esc(sub)}</small></a>')
            mlinks.append(f'<a href="{h}"{ac}><span class="pn">{pn}</span>{ic} {esc(t)}</a>')
        desktop.append(
            f'<div class="ng{" on" if is_on else ""}">'
            f'<button type="button" class="ngb" aria-haspopup="true" aria-expanded="false">'
            f'<span class="gn">{gn}</span><span class="gi">{gi}</span><span class="gt">{esc(gname)}</span><i>▾</i></button>'
            f'<div class="ndd" role="menu"><b class="ndh">{gn} {gi} {esc(gname)}</b>{"".join(links)}</div></div>'
        )
        mobile.append(f'<div class="ndg"><b class="ndgh">{gn} {gi} {esc(gname)}</b><div class="ndgl">{"".join(mlinks)}</div></div>')
    return "".join(desktop), "".join(mobile)

LEGEND = [("key","重点","**金色粗体 + 荧光底**","必须记住的核心句、核心教义"),
          ("chr","基督·福音核心","^^玫红粗体 + 实线下划线^^","指向基督位格与工作的枢纽句"),
          ("cov","圣约线索","==紫色 + 双下划线 + 淡紫底==","恩典之约、立约记号、约的应许与应验"),
          ("hard","难点","!!红色 + 波浪线!!","历来争议与常见误区"),
          ("term","术语","[[青色 + 虚线]]","专有名词、地名、原文概念"),
          ("mem","记忆钩","@@粉色 + 点线 + 粗体@@","口诀、对照、一句话记忆点"),
          ("appl","应用","++绿色底块++","今天怎样活出来"),
          ("wrong","误区","~~灰色删除线~~","改革宗正统所拒绝的观点")]
def legend_bar():
    chips = "".join(f'<span class="lgc">{md(m)}<small>{esc(t)}</small></span>' for _, t, m, _ in LEGEND)
    return (f'<details class="legend" id="legend"><summary><span>🎨 标记图例</span><em>全站统一 · 点开查看</em></summary><div class="lg-in">{chips}'
            '<span class="lgc"><span class="vsx">太1:1</span><small>经文出处：点按弹出和合本修订版，再点收起</small></span>'
            '<span class="lgc"><span class="lg-cci">📘📗📕📙</span><small>信条逐字引文（左边框颜色区分）</small></span>'
            '<span class="lg-tools"><button type="button" class="btn sm" id="markbtn" aria-pressed="true">🖍️ 标记：开</button><button type="button" class="btn sm" id="smoothbtn" aria-pressed="true">🌊 顺滑滚动：开</button></span></div></details>')

def _quick(fn):
    from quick import quick
    g = {"matthew.html":"mat","mark.html":"mrk","luke.html":"luk","john.html":"jhn"}.get(fn)
    return quick(fn, g)

def extract_notes(body):
    """把穿插在正文中间的说明/图例/方法注释（<p class="note">）集中到页面底部低调区块。"""
    notes = []
    def _grab(m):
        inner = m.group(1).strip()
        if inner: notes.append(inner)
        return ""
    body = re.sub(r'<p class="note">(.*?)</p>', _grab, body, flags=re.S)
    if not notes: return body, ""
    lis = "".join(f'<li>{n}</li>' for n in notes)
    block = f'<details class="page-notes glass" id="page-notes"><summary><span>📌 本页说明与注释</span><em>{len(notes)} 条 · 点开查看</em></summary><ul>{lis}</ul></details>'
    return body, block

def page(fn, title, sub, body, hero_cls="", extra_head=""):
    import imap
    body = number_body(imap.for_page(fn) + body)
    body, pnotes = extract_notes(body)
    nav_desktop, nav_mobile = _render_nav(fn)
    idx = [h for h, _, _ in NAV].index(fn)
    prv = NAV[idx-1] if idx > 0 else None; nxt = NAV[idx+1] if idx < len(NAV)-1 else None
    pn_code = NAV_META[fn][1]
    pn = '<nav class="pn">' + (f'<a href="{prv[0]}">← {prv[1]} {prv[2]}</a>' if prv else '<span></span>') + (f'<a href="{nxt[0]}">{nxt[1]} {nxt[2]} →</a>' if nxt else '<span></span>') + '</nav>'
    bk = {"matthew.html":' data-bk="MAT"',"mark.html":' data-bk="MRK"',"luke.html":' data-bk="LUK"',"john.html":' data-bk="JHN"'}.get(fn, "")
    maps_js = f'<script src="assets/maps.js?v={ASSET_V}" defer></script>' if 'class="mapmod"' in body else ''
    return f'''<!doctype html><html lang="zh-CN" data-theme="night"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title) + " · " if title != "四福音书" else ""}四福音书 · 欧陆改革宗深读 GROKstudy {VER}</title><meta name="description" content="{esc(sub)}"><meta name="theme-color" content="#0b1226"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22%3E%3Ctext y=%22.9em%22 font-size=%2290%22%3E✝️%3C/text%3E%3C/svg%3E">
<script>try{{var d=document.documentElement,t=localStorage.getItem('fg-theme');if(t)d.dataset.theme=t;if(localStorage.getItem('fg-toc')==='0')d.classList.add('toc-off');if(localStorage.getItem('fg-mark')==='0')d.classList.add('nomark');var w=+localStorage.getItem('fg-tocw');if(w>=220&&w<=720)d.style.setProperty('--tocw',w+'px')}}catch(e){{}}</script>
<link rel="stylesheet" href="assets/style.css?v={ASSET_V}"><script type="speculationrules">{{"prefetch":[{{"where":{{"selector_matches":".mainnav a, .pn a"}},"eagerness":"moderate"}}]}}</script>{extra_head}</head><body>
<div class="sky" aria-hidden="true"><i class="c1"></i><i class="c2"></i><i class="c3"></i><i class="c4"></i></div><div id="prog"></div>
<header class="top" id="topbar"><button id="tocbtn" class="ib" aria-label="目录" title="显示/隐藏目录 (T)">☰</button><a class="brand" href="index.html">✝️ <b>四福音书</b><small>{VER}</small></a>
<nav class="mainnav" id="mainnav" aria-label="全站导航">{nav_desktop}</nav><button id="searchbtn" class="ib" aria-label="全站搜索" title="全站搜索 (/)">🔍</button><button id="navbtn" class="ib" aria-label="页面菜单">▦</button><button id="markbtn2" class="ib" aria-label="标记开关" title="重点标记 开/关 (M)">🖍️</button><button id="themebtn" class="ib" aria-label="切换主题" title="切换明暗">🌗</button></header>
<div class="navdrop" id="navdrop">{nav_mobile}</div>
<aside id="toc" aria-label="本页目录"><div class="toc-h"><b>📑 本页目录</b><button class="ib sm" id="tocx" aria-label="收起目录">✕</button><div class="toclv" role="group" aria-label="目录展开层级"><span>展开到</span><button type="button" class="btn sm" data-tx="l1" aria-pressed="false">1级</button><button type="button" class="btn sm" data-tx="l2" aria-pressed="true">2级</button><button type="button" class="btn sm" data-tx="l3" aria-pressed="false">3级</button><button type="button" class="btn sm" data-tx="all" aria-pressed="false">全部</button></div><input id="tocq" type="search" placeholder="🔍 筛选目录…" aria-label="筛选目录"></div>{toc_from(body)}</aside><div id="tocrs" role="separator" aria-orientation="vertical" aria-label="拖动调整目录宽度（双击复原）" tabindex="0" title="拖动调整目录宽度 · 双击复原"><i></i></div>
<div id="scrim"></div>
<main id="main"{bk}><section class="hero {hero_cls}"><div class="hero-in"><p class="eyebrow"><span class="pbadge">{pn_code}</span>四福音书 · 欧陆改革宗深读 · {VER}</p><h1>{title}</h1><p class="sub">{sub}</p></div></section>
{_quick(fn)}
{body}
<section class="bot-meta" aria-label="页面说明与图例">{pnotes}{legend_bar()}</section>
{pn}
<footer class="foot"><p>四福音书-{DATE.replace("-","")}-{VER}-GROKstudy · 信经与信条引文逐字取自 <a href="https://ccifellowship.org/books/book-of-praise" target="_blank" rel="noopener">ccifellowship.org《敬拜手册》</a> · 经文为和合本修订版 RCUV 2010。</p></footer>
</main><button id="totop" class="fab" aria-label="回到顶部">↑</button><button id="totoc" class="fab fab-toc" aria-label="回到本页目录" title="回到本页目录">📑</button>
<div id="searchmodal" class="smodal" hidden role="dialog" aria-modal="true" aria-label="全站搜索"><div class="smodal-box glass"><header><b>🔍 全站搜索</b><input id="smodal-q" type="search" placeholder="搜关键词、人名、地名、经文（如 登山宝训 / 挽回祭 / 约3:16）…" autocomplete="off"><button type="button" class="ib sm" id="smodal-x" aria-label="关闭搜索">✕</button></header><div id="smodal-res" class="smodal-res"><p class="smodal-hint">输入关键词即可搜索全站 16 页标题、小节与核心条目。</p></div></div></div>
<div id="imgmodal" class="imodal" hidden role="dialog" aria-modal="true" aria-label="放大查看讲解图"><div class="imodal-box glass"><header><b id="imodal-t">🔍 讲解图放大查看</b><button type="button" class="ib sm" id="imodal-x" aria-label="关闭放大图">✕</button></header><div id="imodal-bd" class="imodal-bd"></div></div></div>
<script src="assets/app.js?v={ASSET_V}" defer></script><script src="assets/verse.js?v={ASSET_V}" defer></script>{maps_js}</body></html>'''

_W = json.load(open("/workspace/Westminster-Standards-GROKstudy/generator/data/standards.json"))
def _ws(t): return re.sub(r'⟦\d+⟧', '', t)
def wq(kind, a, b=None, ex=None):
    """威斯敏斯特引文（RTF-USA 简体中文译本，贾少彬 译）。kind: wcf(ch,sec) / wsc(q) / wlc(q)"""
    if kind == 'wcf':
        full = _ws(_W['wcf'][a-1]['secs'][b-1]['text']); label = f"威斯敏斯特信仰告白 {a}.{b}（{_W['wcf'][a-1]['title']}）"
    else:
        it = _W[kind][a-1]; full = _ws(it['ques']) + "　" + _ws(it['ans']); label = ("威斯敏斯特小要理问答" if kind=='wsc' else "威斯敏斯特大要理问答") + f" 第{a}问"
    body = ex or full
    if ex: assert ex in full, (kind, a, b, ex)
    QUOTES.append(('w'+kind, (a, b), body))
    return (f'<blockquote class="cci ws" data-cci="w"><div class="cci-h"><span class="tag">📙 {esc(label)}{"（节录）" if ex else ""}</span>'
            f'<span class="src">RTF-USA 中文译本</span></div><p>{esc(body)}</p></blockquote>')

_CORP = json.load(open("/workspace/cci_crawl/corpus.json"))
def _ns(t): return re.sub(r'\s+', '', t)
def sq(path, ex, label=None):
    """CCI 讲道/书籍逐字节录（ccifellowship.org）。"""
    full = _CORP[path]["text"]; assert _ns(ex) in _ns(full), (path, ex)
    title = label or _CORP[path].get("title", path); url = "https://ccifellowship.org" + path
    QUOTES.append(('sermon', path, ex))
    return (f'<blockquote class="cci sm" data-cci="s"><div class="cci-h"><span class="tag">🎙️ CCI 讲道 · {esc(title)}（节录）</span>'
            f'<a href="{url}" target="_blank" rel="noopener">CCI 原文 ↗</a></div><p>{esc(ex)}</p></blockquote>')
