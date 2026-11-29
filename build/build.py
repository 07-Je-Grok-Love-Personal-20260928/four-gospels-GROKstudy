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
def W(fn, html):
    html = html.replace('<body>', '<body>' + maps.symbols(html, D), 1)
    n0 = vref.STATS['refs']; html = vref.wrap(html); html = _attr_refs(html); html = _json_refs(html)
    vref.STATS['pages'][fn] = vref.STATS['refs'] - n0
    open(os.path.join(D, fn), "w", encoding="utf-8").write(html); print("wrote", fn, len(html)//1024, "KB")
W("index.html", page("index.html", "四福音书深读", "马太 · 马可 · 路加 · 约翰 · 整本圣经与圣约 · 时间故事地图 · 欧陆改革宗 · 三项联合信条与三大信经逐字对照", p_misc.index(EPS), "home"))
W("bible.html", page("bible.html", "整本圣经与圣约", "先看全景：福音书在创造—堕落—救赎—成全的救赎历史与恩典之约中的位置", p_whole.build()))
W("history.html", page("history.html", "时间 · 故事 · 地图", "主前 63–主后 95：第二圣殿时期、耶稣生平十幕、巴勒斯坦地图、耶路撒冷受难周、文化与群体", p_hist.build()))
W("maps.html", page("maps.html", "地图 · 历史 · 文化", "罗马世界、加利利海、地形剖面、希律圣殿：每张图都有离线讲解图 + 多源实时地图", p_maps.build()))
SUB = {"mat":"君王弥赛亚与天国：应验旧约的大卫子孙、五篇讲论、大使命","mrk":"受苦的仆人：立刻行动的神的儿子，十字架是认信的高峰",
       "luk":"万人的救主：按次序考察的历史、寻找失丧的人、圣灵与祷告","jhn":"道成肉身的神子：七神迹、七个“我是”、信而得生命"}
for e in EPS: W(e["fn"], page(e["fn"], f'{e["ic"]} {e["n"]}', SUB[e["id"]], gospel(e)))
W("synoptic.html", page("synoptic.html", "对观 · 和谐 · 受难周", "对观问题与改革宗默示观、福音和谐对照表、受难周逐日、十架七言、复活显现", p_syn.build()))
W("doctrine.html", page("doctrine.html", "教义主题 · 信条对照", "十大教义主题，从福音书经文到三项联合信条（CCI 逐字）与威斯敏斯特标准", p_doc.build()))
W("creeds.html", page("creeds.html", "三大普世信经", "使徒信经 · 尼西亚信经 · 亚他那修信经：干净背诵版、深度对比、为何有三份", p_creed.build()))
W("memory.html", page("memory.html", "记忆 · 自测", "口诀、钥字、记忆卡、钥节填空、题库小考、记忆宫殿与通读计划", p_mem.build(EPS)))
import p_v22
W("media.html", page("media.html", "视频 · 动画", "十幕离线动画看懂从应许到成全；BibleProject 官方普通话视频（点击后载入）与改革宗对照", p_v22.media_page()))
json.dump([[k, str(a), b] for k, a, b in QUOTES], open(os.path.join(ROOT, "build", "quotes.json"), "w"), ensure_ascii=False, indent=0)
stats_f = os.path.join(ROOT, "build", "verify_stats.json")
stats = json.load(open(stats_f)) if os.path.exists(stats_f) else [["状态", "尚未运行 verify.py"]]
VST = rcuv.build_json(D, os.path.join(ROOT, "build", "data", "vstats.json"))
stats = stats + [["经文弹出（和合本修订版 RCUV 2010）", f'全站 {VST["refs"]} 处出处可点按（{VST["unique_refs"]} 个不同出处）；所需 {VST["needed"]} 节中 {VST["embedded"]} 节已离线打包，缺 {len(VST["missing"])} 节'],
                  ["经文来源", "信望爱站 bible.fhl.net JSON API（version=rcuv，简体），构建时缓存 1189 章，按卷打包为 assets/data/rcuv/*.json，首次点按时才载入"]]
W("sources.html", page("sources.html", "来源 · 校验", "引用来源、逐字校验结果、局限说明与版本记录", p_misc.sources(stats)))
open(os.path.join(D, ".nojekyll"), "w").write("")
VST = rcuv.build_json(D, os.path.join(ROOT, "build", "data", "vstats.json"))
print("quotes:", len(QUOTES))
