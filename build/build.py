# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from common import page, QUOTES, VER, DATE, md
from gsp1 import MAT, MRK; from gsp2 import LUK, JHN
from gpage import gospel
import vref, rcuv, html as _H, re as _re
import geo, palgeo, p_whole, p_hist, p_syn, p_doc, p_creed, p_mem, p_misc, p_maps, maps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "docs")
os.makedirs(os.path.join(D, "assets", "geo"), exist_ok=True)
geo.base_svg(os.path.join(D, "assets", "geo", "med.svg")); palgeo.base_svg(os.path.join(D, "assets", "geo", "pal.svg"))
EPS = [MAT, MRK, LUK, JHN]
def _attr_refs(html):
    """地图热点 data-i 里的经文出处：另存一份已包好 .vr 的 data-ih，供讲解图信息栏点按弹出。"""
    def f(m):
        raw = _H.unescape(m.group(1)); w = vref.wrap_text(_H.escape(raw, quote=False), None)
        return m.group(0) + (f' data-ih="{_H.escape(w, quote=True)}"' if w != _H.escape(raw, quote=False) else '')
    html = _re.sub(r'data-i="([^"]*)"', f, html)
    def g(m):
        d = json.loads(_H.unescape(m.group(1)))
        for k in ("pts", "polys"):
            for p in d.get(k, []):
                if p.get("i"):
                    w = vref.wrap_text(_H.escape(p["i"], quote=False), None)
                    if 'class="vr"' in w: p["ih"] = w
        return 'data-map="' + _H.escape(json.dumps(d, ensure_ascii=False, separators=(",", ":")), quote=True) + '"'
    return _re.sub(r'data-map="([^"]*)"', g, html)
def _json_refs(html):
    """记忆页题库 JSON：填空出处给 key，测验解析给已包好的 HTML。"""
    m = _re.search(r'(<script id="qdata" type="application/json">)(.*?)(</script>)', html, _re.S)
    if not m: return html
    d = json.loads(m.group(2))
    for c in d.get("cz", []):
        w = vref.wrap_text(_H.escape(c["r"], quote=False), None); k = _re.search(r'data-r="([^"]+)"', w)
        if k: c["k"] = k.group(1)
    for q in d.get("q", []):
        if q.get("x"):
            w = vref.wrap_text(_H.escape(q["x"], quote=False), None)
            if 'class="vr"' in w: q["xh"] = w
    js = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    return html[:m.start(2)] + js + html[m.end(2):]
SEARCH_INDEX = []
def _mobile_tables(html):
    """v2.4.0：自动为所有表格的 td 注入 data-th 列名，以便窄屏转为卡片式（无截断）；含 colspan/rowspan 的表格标记为横向滚动并加滑动提示。"""
    def _proc(m):
        wrap_cls = m.group(1); tbl_html = m.group(2)
        if 'colspan' in tbl_html or 'rowspan' in tbl_html:
            return f'<div class="{wrap_cls} tbl-scroll"><div class="tbl-hint" aria-hidden="true">← 左右滑动查看完整表格 →</div>{tbl_html}</div>'
        ths = [_re.sub(r'<[^>]+>', '', h).strip() for h in _re.findall(r'<th[^>]*>(.*?)</th>', tbl_html, _re.S)]
        if not ths:
            if '<thead' in tbl_html: return m.group(0)
            def _tr2(tm):
                row = tm.group(1); idx = [0]
                def _td2(dm):
                    i = idx[0]; idx[0] += 1
                    return f'<td{dm.group(1)} data-th="">{dm.group(2)}</td>'
                return '<tr>' + _re.sub(r'<td([^>]*)>(.*?)</td>', _td2, row, flags=_re.S) + '</tr>'
            tbl_html = _re.sub(r'<tr>(.*?)</tr>', _tr2, tbl_html, flags=_re.S)
            return f'<div class="{wrap_cls} tbl-card tbl-kv">{tbl_html}</div>'
        def _tr(tm):
            row = tm.group(1); idx = [0]
            def _td(dm):
                i = idx[0]; idx[0] += 1
                lbl = _H.escape(ths[i] if i < len(ths) else "", quote=True)
                return f'<td{dm.group(1)} data-th="{lbl}">{dm.group(2)}</td>'
            return '<tr>' + _re.sub(r'<td([^>]*)>(.*?)</td>', _td, row, flags=_re.S) + '</tr>'
        tbl_html = _re.sub(r'<tbody>(.*?)</tbody>', lambda bm: '<tbody>' + _re.sub(r'<tr>(.*?)</tr>', _tr, bm.group(1), flags=_re.S) + '</tbody>', tbl_html, flags=_re.S)
        return f'<div class="{wrap_cls} tbl-card">{tbl_html}</div>'
    return _re.sub(r'<div class="(tbl[^"]*)">(<table.*?</table>)</div>', _proc, html, flags=_re.S)

def _collect_search(fn, html):
    """v2.4.0：提取全站标题与摘要，写入 assets/search-index.json 供站内搜索使用。"""
    mt = _re.search(r'<h1>(.*?)</h1>', html, _re.S)
    ptitle = _re.sub(r'<[^>]+>', '', mt.group(1)).strip() if mt else fn
    m = _re.search(r'<main[^>]*>(.*?)</main>', html, _re.S)
    body = m.group(1) if m else html
    heads = list(_re.finditer(r'<h([234]) id="([^"]+)"[^>]*>(.*?)</h\1>', body, _re.S))
    for i, hm in enumerate(heads):
        hid = hm.group(2)
        htxt = _re.sub(r'<[^>]+>', '', hm.group(3)).strip()
        start = hm.end(); end = heads[i+1].start() if i+1 < len(heads) else len(body)
        chunk = _re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', body[start:end], flags=_re.S)
        txt = _re.sub(r'\s+', ' ', _re.sub(r'<[^>]+>', ' ', chunk)).strip()
        SEARCH_INDEX.append({"p": fn, "pt": ptitle, "id": hid, "t": htxt, "s": txt[:260]})

def W(fn, html):
    html = html.replace('<body>', '<body>' + maps.symbols(html, D), 1)
    n0 = vref.STATS['refs']; html = vref.wrap(html); html = _attr_refs(html); html = _json_refs(html)
    html = _mobile_tables(html)
    _collect_search(fn, html)
    vref.STATS['pages'][fn] = vref.STATS['refs'] - n0
    open(os.path.join(D, fn), "w", encoding="utf-8").write(html); print("wrote", fn, len(html)//1024, "KB")
W("index.html", page("index.html", "四福音书", "一位基督，四重见证 · 从旧约应许到十字架与空坟墓的欧陆改革宗深读", p_misc.index(EPS), "hero-home"))
W("bible.html", page("bible.html", "整本圣经与圣约", "先看全景：福音书在创造—堕落—救赎—成全的救赎历史与恩典之约中的位置", p_whole.build()))
W("history.html", page("history.html", "时间 · 故事 · 地图", "主前 63–主后 95：第二圣殿时期、耶稣生平十幕、巴勒斯坦地图、耶路撒冷受难周、文化与群体", p_hist.build()))
W("maps.html", page("maps.html", "地图 · 历史 · 文化", "罗马世界、加利利海、地形剖面、希律圣殿：每张图都有离线讲解图 + 多源实时地图", p_maps.build()))
SUB = {"mat":"君王弥赛亚与天国：应验旧约的大卫子孙、五篇讲论、大使命","mrk":"受苦的仆人：立刻行动的神的儿子，十字架是认信的高峰",
       "luk":"万人的救主：按次序考察的历史、寻找失丧的人、圣灵与祷告","jhn":"道成肉身的神子：七神迹、七个“我是”、信而得生命"}
for e in EPS: W(e["fn"], page(e["fn"], f'{e["ic"]} {e["n"]}', SUB[e["id"]], gospel(e)))
W("synoptic.html", page("synoptic.html", "对观 · 和谐 · 受难周", "对观问题与改革宗默示观、福音和谐对照表、受难周逐日、十架七言、复活显现", p_syn.build()))
import p_topics
W("topics.html", page("topics.html", "核心专题", "登山宝训与主祷文 · 弥赛亚预言与旧约应验总谱 · 橄榄山讲论与改革宗末世观", p_topics.build()))
W("doctrine.html", page("doctrine.html", "教义主题 · 信条对照", "十大教义主题，从福音书经文到三项联合信条（CCI 逐字）与威斯敏斯特标准", p_doc.build()))
W("creeds.html", page("creeds.html", "三大普世信经", "使徒信经 · 尼西亚信经 · 亚他那修信经：干净背诵版、深度对比、为何有三份", p_creed.build()))
W("memory.html", page("memory.html", "记忆 · 自测", "口诀、钥字、记忆卡、钥节填空、题库小考、记忆宫殿与通读计划", p_mem.build(EPS)))
import p_v22
W("media.html", page("media.html", "视频 · 动画", "十幕离线动画看懂从应许到成全；BibleProject 官方普通话视频与改革宗对照", p_v22.media_page()))
json.dump([[k, str(a), b] for k, a, b in QUOTES], open(os.path.join(ROOT, "build", "quotes.json"), "w"), ensure_ascii=False, indent=0)
stats_f = os.path.join(ROOT, "build", "verify_stats.json")
stats = json.load(open(stats_f)) if os.path.exists(stats_f) else [["状态", "尚未运行 verify.py"]]
VST = rcuv.build_json(D, os.path.join(ROOT, "build", "data", "vstats.json"))
stats = stats + [["经文弹出（和合本修订版 RCUV 2010）", f'全站 {VST["refs"]} 处出处可点按（{VST["unique_refs"]} 个不同出处）；所需 {VST["needed"]} 节中 {VST["embedded"]} 节已离线打包，缺 {len(VST["missing"])} 节'],
                  ["经文来源", "信望爱站 bible.fhl.net JSON API（version=rcuv，简体），构建时缓存 1189 章，按卷打包为 assets/data/rcuv/*.json，首次点按时才载入"]]
W("guide.html", page("guide.html", "阅读导览 · 使用说明", "七步学习路线、四福音总思维导图、八种标注体系与站内阅读工具说明", p_misc.guide(EPS)))
W("sources.html", page("sources.html", "来源 · 校验", "引用来源、逐字校验结果、局限说明与版本记录", p_misc.sources(stats)))
open(os.path.join(D, ".nojekyll"), "w").write("")
VST = rcuv.build_json(D, os.path.join(ROOT, "build", "data", "vstats.json"))
json.dump(SEARCH_INDEX, open(os.path.join(D, "assets", "search-index.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("search index:", len(SEARCH_INDEX), "quotes:", len(QUOTES))
