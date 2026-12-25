# -*- coding: utf-8 -*-
"""v2.2.0 新增模块：文化区域图、农事年历、语言地图、日期满足、三个逾越节、时辰表盘、耶稣重演以色列、争议经文、视频与离线动画、必背钥节。"""
import json, math, re
from common import md, esc, cq, wq
import maps, palgeo
from maps import module, hot, usepal, pt, PL

# ---------- 1. 文化区域图 ----------
PL.update({
 "gerizim": (32.200, 35.273, "基利心山", "撒玛利亚人的圣山与圣殿遗址（约4:20“我们的祖宗在这山上礼拜”）"),
 "sebaste": (32.276, 35.193, "撒玛利亚城（塞巴斯特）", "大希律重建并献给奥古斯都，城中有凯撒神庙：外邦皇帝崇拜进入以色列旧都"),
 "scytho": (32.500, 35.502, "西古提波利（伯珊）", "低加波利中唯一位于约但河西的城：剧场、神庙、希腊化生活"),
 "gerasa2": (32.281, 35.891, "格拉森城（杰拉什）", "低加波利大城：柱廊大街、宙斯与亚底米神庙"),
 "petra": (31.10, 35.45, "往佩特拉（拿巴提）", "拿巴提王亚哩达的王国；安提帕休了其女而娶希罗底（可6:17-18）"),
})
CZ = [
 ("犹太：圣殿与律法的中心", "#ff6b8b", [(34.72,32.06),(35.56,32.06),(35.52,31.45),(34.95,31.40),(34.62,31.70)],
  "犹太人的心脏：圣殿、祭司、公会、经学。耶路撒冷人看不起加利利（约7:52）。耶稣在这里被弃绝，也在这里完成救赎（路13:33）。"),
 ("加利利：外邦环绕的犹太地", "#60a5fa", [(35.08,33.10),(35.62,33.10),(35.65,32.72),(35.55,32.55),(35.30,32.52),(35.05,32.80)],
  "犹太人为主，四围是外邦城市，被称为“外邦人的加利利”（太4:15；赛9:1-2）。农渔为生，口音特别（太26:73）。大光先照在这里。"),
 ("撒玛利亚：被视为“半个以色列”", "#fb923c", [(34.90,32.55),(35.55,32.55),(35.56,32.06),(34.85,32.06)],
  "亚述移民与北国余民混居（王下17:24）；只认摩西五经，在基利心山敬拜（约4:20）。耶稣却必须经过（约4:4），并以撒玛利亚人为爱邻舍的榜样（路10:33）。"),
 ("比利亚：约但河东的朝圣路", "#38bdf8", [(35.58,32.45),(35.85,32.38),(35.86,31.60),(35.58,31.62)],
  "犹太人往返加利利与耶路撒冷常走河东以避开撒玛利亚。耶稣最后一程经过这里（可10:1）；施洗约翰在马盖拉斯堡被斩。"),
 ("低加波利：希腊化十城", "#a3e635", [(35.64,32.96),(36.12,32.92),(36.22,32.30),(35.86,32.20),(35.50,32.42),(35.62,32.48)],
  "剧场、神庙、浴场、养猪（可5:11）：典型外邦文化。得医治的人在这里传扬（可5:20）；耶稣在此喂饱四千人（可8:1-9）。"),
 ("腓尼基：推罗、西顿商港", "#22d3ee", [(35.08,33.08),(35.30,33.08),(35.48,33.62),(35.30,33.66)],
  "古老的航海商城，巴力崇拜的故乡（王上16:31）。迦南妇人的信心在这里被称赞（太15:21-28）；推罗西顿若见这些异能早已悔改（太11:21）。"),
 ("北方外邦地：潘神与凯撒", "#c084fc", [(35.62,33.38),(36.40,33.32),(36.62,32.82),(36.10,32.90),(35.66,32.98)],
  "希律腓力的分封地，居民多为外邦人。凯撒利亚腓立比有潘神洞与奥古斯都神庙——就在这里，彼得认信“你是基督，是永生上帝的儿子”（太16:13-16）。"),
 ("以土买：以东人的后裔", "#f472b6", [(34.85,31.42),(35.45,31.45),(35.40,31.08),(34.85,31.08)],
  "希律家族的故乡。以扫的后裔坐在雅各的宝座上：所以“生来作犹太人之王的在哪里”（太2:2）是对希律的直接挑战。"),
]
CSITES = [("jerusalem","#ffc94a"),("gerizim","#fb923c"),("sebaste","#fb923c"),("caesarea","#94a3b8"),("cphilippi","#c084fc"),
          ("tiberias","#60a5fa"),("sepphoris","#60a5fa"),("capernaum","#60a5fa"),("scytho","#a3e635"),("gerasa2","#a3e635"),("tyre","#22d3ee"),("sidon","#22d3ee")]
CROSS = ["capernaum","tyre","sidon","cphilippi","capernaum"]
def culture_map():
    P = palgeo.P
    s = ['<div class="maptools"><button type="button" class="lb on" data-l="cz" style="--c:#ff6b8b">🎨 文化区</button><button type="button" class="lb on" data-l="cs" style="--c:#ffc94a">🏛️ 宗教 / 权力中心</button><button type="button" class="lb on" data-l="cx" style="--c:#c084fc">🚶 越界之旅（可7–8）</button></div>',
         f'<div class="mapscroll" tabindex="0" aria-label="可左右滑动查看完整地图"><svg class="csvg" viewBox="0 0 {palgeo.W} {palgeo.H}" role="img" aria-label="一世纪巴勒斯坦文化区域示意图">{usepal()}<g class="lyr" data-l="cz">']
    for n, c, poly, i in CZ:
        d = "M" + " L".join(f"{P(lo,la)[0]:.0f},{P(lo,la)[1]:.0f}" for lo, la in poly) + "Z"
        cx = sum(P(lo, la)[0] for lo, la in poly)/len(poly); cy = sum(P(lo, la)[1] for lo, la in poly)/len(poly)
        s.append(f'<g class="hot zone" tabindex="0" role="button" data-n="{esc(n)}" data-i="{esc(i)}"><path d="{d}" fill="{c}" fill-opacity=".28" stroke="{c}" stroke-width="2.5" stroke-dasharray="7 4"/><text x="{cx:.0f}" y="{cy:.0f}" text-anchor="middle" font-size="14">{esc(n.split("：")[0])}</text></g>')
    s.append('</g><g class="lyr" data-l="cx">')
    pts = " ".join(f"{P(PL[k][1],PL[k][0])[0]:.0f},{P(PL[k][1],PL[k][0])[1]:.0f}" for k in CROSS)
    s.append(f'<polyline points="{pts}" class="xpath" fill="none" stroke="#e879f9" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append('</g><g class="lyr" data-l="cs">')
    for k, c in CSITES:
        la, lo, n, i = PL[k]; x, y = P(lo, la); s.append(hot(x, y, n, i, c, r=6, fs=12))
    s.append('</g></svg></div>')
    live = {"c": [32.45, 35.5], "z": 8, "base": "dare",
            "polys": [{"n": n, "c": c, "i": i, "p": [[la, lo] for lo, la in p]} for n, c, p, i in CZ],
            "pts": [pt(k) for k, _ in CSITES], "lines": [{"n": "越界之旅：迦百农 → 推罗 → 西顿 → 凯撒利亚腓立比", "c": "#e879f9", "p": [[PL[k][0], PL[k][1]] for k in CROSS]}]}
    notes = [("🧭", "**一句话**：耶稣的地上事工只有约一百五十公里长，却穿过了八种文化。福音在这里先**向犹太人**，又预先**跨越边界**，为“直到地极”（{{徒1:8}}）开路。"),
             ("🧱", "^^三道墙被拆毁^^：族群之墙（撒玛利亚，{{约4:9}}）、洁净之墙（低加波利的猪群与坟地，{{可5:1-20}}）、宗教之墙（潘神洞前的认信，{{太16:13-16}}）。==约的应许本来就包括万国==（{{创12:3}}）。"),
             ("⚠️", "!!区域边界是近似的!!：古代边界随政权变动。文化标签只说主流，不说每个人；加利利也有外邦人，低加波利也有犹太人。"),
             ("🌱", "++应用++：教会不是单一文化俱乐部。从你最难跨过的那道墙开始爱人。")]
    return module("map-culture", "🎭", "文化区域图：福音跨越的八种文化", "点按色块看文化特征与经文；底图为 Natural Earth 真实地形，区块为示意", "".join(s), live, notes, "#e879f9")

# ---------- 2. 农事与气候年历 ----------
MONTHS = ["9月","10月","11月","12月","1月","2月","3月","4月","5月","6月","7月","8月"]
AGRI = [  # (名称, icon, 起, 止(含), 颜色, 说明)
 ("秋雨（早雨）", "🌧️", 1, 2, "#60a5fa", "早雨软化硬土，开犁撒种（雅5:7“秋雨春雨”）"),
 ("冬季雨季", "☔", 2, 5, "#3b82f6", "全年降雨的七成落在冬天；献殿节（修殿节）“正是冬天”（约10:22-23）"),
 ("撒种", "🌱", 2, 4, "#a3e635", "撒种的比喻：先撒后犁，所以种子落在路旁、石头地、荆棘里（可4:3-8）"),
 ("春雨（晚雨）", "🌦️", 6, 7, "#38bdf8", "使庄稼灌浆；之后半年几乎无雨"),
 ("大麦收割", "🌾", 7, 7, "#facc15", "逾越节后献初熟的大麦捆；五饼是“大麦饼”（约6:9）。基督“初熟的果子”在此季复活（林前15:20）"),
 ("小麦收割", "🌾", 8, 9, "#f59e0b", "到五旬节（七七节）结束；“庄稼熟了，可以收割了”（约4:35）；一粒麦子落在地里（约12:24）"),
 ("无花果·葡萄", "🍇", 9, 11, "#c084fc", "夏果成熟。看无花果树发嫩长叶就知道夏天近了（太24:32）；不结果的无花果树（路13:6-9）"),
 ("橄榄·住棚节", "🫒", 0, 2, "#34d399", "秋收结束，守住棚节；“人若渴了，到我这里来喝！”（约7:37）"),
]
def agri():
    head = "".join(f'<span class="am">{m[:-1]}<i>月</i></span>' for m in MONTHS)
    rows = []
    for k, (n, ic, a, b, c, i) in enumerate(AGRI):
        rows.append(f'<div class="ar"><span class="an">{ic} {esc(n)}</span><span class="atrack"><span class="hot abar" tabindex="0" role="button" data-n="{esc(n)}" data-i="{esc(i)}" style="--c:{c};--a:{a};--b:{b+1};--k:{k}"></span></span></div>')
    fest = [("逾越节", 7.4, "#ff5c93"), ("五旬节", 9.0, "#fb923c"), ("住棚节", 1.6, "#34d399"), ("献殿节", 3.8, "#60a5fa")]
    fl = "".join(f'<span class="af" style="--x:{x};--c:{c}">{n}</span>' for n, x, c in fest)
    return (f'<div class="fw-wrap agri-wrap"><figure class="agri glass"><div class="ahead"><span class="an">季节 / 农事</span><span class="atrack am-row">{head}</span></div>{"".join(rows)}'
            f'<div class="ar afest"><span class="an">🕎 节期</span><span class="atrack">{fl}</span></div>'
            '<figcaption>犹太年历以秋季为一年之始的农事节奏（示意，按今日公历月份标注）。点按色条看经文。</figcaption></figure></div>'
            '<div class="mm-info fw-info" aria-live="polite">👆 点按色条，看这一季节在福音书里出现在哪里。</div>'
            '<div class="callout c-key"><b>💡 为什么要懂农事？</b><p>' + md("耶稣的比喻几乎都取材于这块地的一年四季。^^神在创造里预备了讲解救恩的图画^^：撒种—生长—收割，正对应**道的播撒、国度的生长、末日的收割**（{{太13:30}}；{{太13:39}}）。逾越节—初熟节—五旬节—住棚节，则排成**受死—复活—圣灵降临—最终团聚**的次序。") + '</p></div>')

# ---------- 3. 语言地图 ----------
LANG = [["🗣️ 亚兰语", "百姓日常口语", "“大利大，古米！”（{{可5:41}}）；“以法大！”（{{可7:34}}）；“以罗伊！以罗伊！拉马撒巴各大尼？”（{{可15:34}}）；“拉波尼！”（{{约20:16}}）", "道成肉身进入**普通人的语言**；福音书保留原音，见证这是真实历史"],
        ["📜 希伯来语", "圣经、会堂与圣殿", "在拿撒勒会堂念以赛亚书（{{路4:16-21}}）；“和散那”出自{{诗118:25}}", "旧约是耶稣自己的圣经；^^祂是旧约的实体^^"],
        ["🏛️ 希腊语", "东地中海通用语、七十士译本", "希腊人来求见耶稣（{{约12:20-21}}）；四福音书都用希腊文写成", "神预备的“通用语”，让福音一次写成就能传遍罗马世界（==日期满足==）"],
        ["🦅 拉丁语", "罗马官方、军队、法律", "百夫长、营楼、银币等拉丁借词；十字架名号用三种文字写成（{{约19:20}}）", "世上的权力宣告了“犹太人的王”，却不知道自己在宣告真理"]]
def languages():
    return ('<div class="tbl"><table><thead><tr><th>语言</th><th>用途</th><th>福音书中的痕迹</th><th>神学意义</th></tr></thead><tbody>' +
            "".join('<tr>' + "".join(f'<td>{md(c)}</td>' for c in r) + '</tr>' for r in LANG) + '</tbody></table></div>' +
            '<div class="tri3"><span style="--c:#60a5fa">希伯来文</span><span style="--c:#c084fc">拉丁文</span><span style="--c:#34d399">希腊文</span><b>“犹太人的王，拿撒勒人耶稣。”</b><small>' + md("{{约19:19-20}}：宗教、政权、文化三种语言，共同宣告同一位王") + '</small></div>')

# ---------- 4. 日期满足 ----------
FUL = [("🏛️ 波斯", "前 539–332", "归回、重建圣殿；以斯拉讲律法，会堂兴起", "#a78bfa"),
       ("🌐 希腊", "前 332–167", "亚历山大东征；希腊语通行；七十士译本", "#60a5fa"),
       ("🕯️ 马加比", "前 167–63", "安提阿古污秽圣殿 → 修殿节；哈斯蒙尼王朝", "#34d399"),
       ("🦅 罗马", "前 63–", "庞培入耶路撒冷；“罗马和平”与大道；大希律", "#fb923c"),
       ("✝️ 基督", "约前 5", "“等到时候成熟，上帝就差遣他的儿子”（加4:4）", "#ffc94a")]
FULC = [("🛣️", "罗马和平与道路", "帝国统一、海陆大道通畅，宣教士几周就能从耶路撒冷到罗马。"),
        ("🗣️", "一种通用语", "希腊语从罗马到亚历山大都能用；旧约已有希腊文译本（七十士译本）。"),
        ("🕍", "会堂网络与散居犹太人", "各城都有会堂、敬畏神的外邦人，成为福音最早的落脚点（{{徒13:14-16}}）。"),
        ("🔭", "弥赛亚盼望", "人们“盼望以色列的安慰者”（{{路2:25}}），但以理的年代预言（{{但9:24-27}}）使盼望升到高点。"),
        ("💔", "律法与哲学的尽头", "律法叫人知罪（{{罗3:20}}）；哲学与宗教都给不出义与生命。")]
def fulness():
    fl = "".join(f'<div class="fstep fl5" style="--c:{c};--k:{k}"><span class="fl-lab">{a}</span><b>{esc(t)}</b><small>{esc(d)}</small></div>' + ('<i class="farr">➜</i>' if k < 4 else '') for k, (a, t, d, c) in enumerate(FUL))
    cs = "".join(f'<div class="kwc glass"><span>{a}</span><b>{esc(t)}</b><p>{md(d)}</p></div>' for a, t, d in FULC)
    return (f'<div class="flow fl-ful">{fl}</div><div class="kws">{cs}</div>'
            '<div class="callout c-cov"><b>🤝 圣约视角</b><p>' + md("{{加4:4-5}}：“时候成熟”（旧和合本作“日期满足”）不是说世界变好了，而是**神的护理**把列国历史排成了恩典之约应验的舞台。四百年“沉默”并不是神缺席：==应许在列国的兴衰中被保守==，直到大卫的子孙在伯利恒出生（{{弥5:2}}）。") + '</p></div>'
            + cq(("bc", 13, "神的护理这一教义给了我们不可言喻的安慰，因为我们从此教义中得知，任何事临到我们皆非出于偶然，都有我们仁慈天父的管理在其中。")))

# ---------- 5. 三个逾越节 ----------
PASS = [("约2:13", "第一个逾越节", "洁净圣殿；“你们拆毁这殿，我三日内要再建立起来”", 6),
        ("约5:1", "“犹太人的一个节期”", "毕士大池边医治；安息日之争开始升高", 30),
        ("约6:4", "第二（或第三）个逾越节", "五饼二鱼；“我就是生命的粮”", 52),
        ("约11:55", "最后的逾越节", "神的羔羊被杀（约19:14、36）", 94)]
def passovers():
    s = ['<figure class="pass3 glass"><div class="p3bar"><i class="p3fill"></i>']
    for k, (r, t, d, x) in enumerate(PASS):
        s.append(f'<div class="p3pt" style="--x:{x}%;--k:{k}"><span class="p3d">🐑</span><b>{esc(t)}</b><em>{r}</em><small>{esc(d)}</small></div>')
    s.append('</div><div class="p3yrs"><span>约主后 27/29</span><span>公开事工 ≈ 三年半</span><span>主后 30 / 33</span></div><figcaption>' + md("约翰按**逾越节**记事。对观福音只记一次上耶路撒冷，约翰却补上了犹太地的事工——**四卷互补，不互相矛盾**。") + '</figcaption></figure>')
    return "".join(s)

# ---------- 6. 时辰表盘 ----------
HRS = [(0, "日出 · 约早上 6 点", "白昼从日出算起，分十二个时辰（约11:9“白天不是有十二小时吗？”）"),
       (3, "第三时 · 约上午 9 点", "原文“第三时”，和合本修订版直接译作“上午九点钟”（可15:25）；五旬节彼得说“现在才早晨九点钟”（徒2:15）"),
       (6, "第六时 · 约正午", "“到了正午，全地都黑暗了”（可15:33）；撒玛利亚妇人正午来打水（约4:6）"),
       (9, "第九时 · 约下午 3 点", "耶稣大声喊叫、断气（可15:34-37）；正是圣殿献晚祭与祷告的时候（徒3:1）"),
       (12, "日落 · 约晚上 6 点", "新的一天从日落开始；安息日将到，必须赶紧安葬（可15:42；约19:31）")]
WATCH = [("一更", "晚上 6–9 点", "可13:35“晚上”"), ("二更", "9–12 点", "“半夜”"), ("三更", "12–3 点", "“鸡叫”"), ("四更", "3–6 点", "耶稣在海面上走（可6:48）")]
def hours():
    cx, cy, R = 200, 200, 150
    s = [f'<div class="fw-wrap hrs-wrap"><figure class="hrs glass"><svg viewBox="0 0 400 230" role="img" aria-label="犹太白昼十二时辰示意"><defs><linearGradient id="hr-sky" x1="0" x2="1"><stop offset="0" stop-color="#fb923c"/><stop offset=".5" stop-color="#facc15"/><stop offset="1" stop-color="#f472b6"/></linearGradient></defs>',
         f'<path d="M{cx-R},{cy} A{R},{R} 0 0 1 {cx+R},{cy}" class="hr-arc"/><line x1="20" y1="{cy}" x2="380" y2="{cy}" class="hr-hz"/><g class="hr-rot" style="transform-origin:{cx}px {cy}px"><circle class="hr-sun" cx="{cx-R}" cy="{cy}" r="13"/></g>']
    for h in range(13):
        a = math.pi - h*math.pi/12; x = cx + R*math.cos(a); y = cy - R*math.sin(a)
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" class="hr-tick"/>')
    for h, n, i in HRS:
        a = math.pi - h*math.pi/12; x = cx + R*math.cos(a); y = cy - R*math.sin(a); lx = cx + (R+0)*math.cos(a)*0.72; ly = cy - R*math.sin(a)*0.72
        col = {0:"#fb923c",3:"#ff5c93",6:"#facc15",9:"#c084fc",12:"#60a5fa"}[h]
        s.append(f'<g class="hot" tabindex="0" role="button" data-n="{esc(n)}" data-i="{esc(i)}"><circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{col}"/><text x="{lx:.0f}" y="{ly+4:.0f}" text-anchor="middle" font-size="13">{n.split(" · ")[0]}</text></g>')
    s.append('</svg><figcaption>白昼十二时辰（日出→日落）· 点按圆点看受难日的时间</figcaption></figure>')
    s.append('<div class="watch">' + "".join(f'<div class="wt"><b>🌙 {a}</b><span>{b}</span><small>{md(c)}</small></div>' for a, b, c in WATCH) + '<p class="note">罗马人把夜分四更（可6:48；13:35）</p></div></div>')
    s.append('<div class="mm-info fw-info" aria-live="polite">👆 点按表盘上的时辰。</div>')
    s.append('<div class="callout c-hard"><b>⚠️ 难点：第三时还是第六时？</b><p>' + md("马可说钉十字架在**第三时**（{{可15:25}}，修订版意译为“上午九点钟”），约翰说彼拉多判案时约在**第六时**（{{约19:14}}，修订版作“约在正午”）。改革宗的回答：①古人看日影计时，只说到**三小时一段**（第三、第六、第九时），约翰明说“**约**”；上午九点到正午之间的事，一人记段首、一人记段尾，并不矛盾。②也有学者认为约翰按罗马人从午夜起算（约早上六点）。^^圣经无误^^不在于现代钟表式的精确，而在于**所断言的都是真的**。") + '</p></div>'
             + cq(("bc", 5, "我们完全相信且毫不怀疑其中所写的一切。")))
    return "".join(s)

# ---------- 7. 耶稣重演以色列 ----------
ISR = [("👶", "神的儿子被召出埃及", "“以色列是我的儿子，我的长子”（出4:22）；“从埃及召我的儿子出来”（何11:1）", "婴孩耶稣从埃及回来（太2:15）"),
       ("🌊", "过红海", "以色列“在云里、海里受洗归了摩西”（林前10:1-2）", "耶稣在约但河受洗，天开了（太3:13-17）"),
       ("🏜️", "旷野四十年", "受试探，发怨言，跌倒（申8:2）", "旷野四十天，三次引申命记得胜（太4:1-11；申8:3；6:16；6:13）"),
       ("⛰️", "西乃山颁律法", "摩西上山领受律法（出19–20）", "耶稣上山，以权柄解明律法：“但是我告诉你们”（太5:1；5:22）"),
       ("👥", "十二支派", "以雅各十二个儿子立国", "拣选十二使徒，重建真以色列（太10:1-4；路22:30）"),
       ("🍇", "葡萄树", "以色列是神栽种却结野葡萄的葡萄园（诗80:8；赛5:1-7）", "“我就是真葡萄树”（约15:1）"),
       ("🍞", "吗哪", "旷野天天降下吗哪（出16）", "“我就是生命的粮”（约6:35、48-51）"),
       ("🌳", "亚当在园中跌倒", "第一个亚当在丰富的园中失败（创3）", "末后的亚当在荒凉的旷野得胜（路3:38–4:2；罗5:19）")]
def israel():
    rows = "".join(f'<div class="isr reveal" style="--i:{k}"><span class="ii">{a}</span><div class="io"><b>{esc(t)}</b><p>{md(o)}</p></div><i class="iarr">⟶</i><div class="in"><p>{md(n)}</p></div></div>' for k, (a, t, o, n) in enumerate(ISR))
    return (f'<div class="isrs"><div class="isr ih"><span></span><b>🇮🇱 以色列（影儿）</b><i></i><b>✝️ 耶稣（实体）</b></div>{rows}</div>'
            '<div class="callout c-cov"><b>🤝 为什么重要？</b><p>' + md("耶稣不只是“应验几处预言”，而是**亲自走完以色列与亚当失败的路**，并且每一步都顺服。这就是改革宗所说基督的==主动顺服==：祂为我们守全律法，又为我们担当刑罚。^^祂的义算为我们的义^^。") + '</p></div>'
            + cq(("hc", 60, "又像我自己已经做到了基督为我成就的完全的顺服一样")))

# ---------- 8. 争议经文 ----------
DEB = [
 ("太16:18", "🪨 “在这磐石上”", [("罗马天主教", "磐石 = 彼得个人 → 教皇继承首位与无误权柄"), ("改革宗", "磐石 = 彼得所认信的基督（祂是房角石，彼前2:4-8）；彼得是第一个认信的使徒，钥匙权交给整个教会（太18:18）")],
  "上下文焦点是“你是基督”这句认信；新约从未提到彼得的继承人。", ("w", "wcf", 25, 6, "除了主耶稣基督，教会别无其他元首。")),
 ("约6:53；太26:26", "🍞 “这是我的身体”", [("罗马天主教", "变质说：饼酒实体变成基督身体，弥撒是献祭"), ("路德宗", "同质说：基督身体“在、与、下”饼酒之中"), ("改革宗", "饼酒是记号与印证；信徒藉圣灵、凭信心真实地与升天的基督相交")],
  "约6:63“圣灵赐人生命，肉体毫无用处”；基督的身体如今在天上（徒3:21）。", ("c", "hc", 78, None)),
 ("约3:5", "💧 “从水和圣灵生”", [("重洗礼生说", "洗礼的水本身使人重生"), ("改革宗", "水指向圣灵的洁净（结36:25-27），重生是圣灵的主权工作（约3:8）；洗礼是记号与印证，不是自动的功效")],
  "尼哥底母是“以色列人的先生”，应当从以西结书明白这话（约3:10）。", ("c", "bc", 34, "这一切不是洗礼之水所带来的功效，而是靠着神的儿子流宝血成就的。")),
 ("太23:37；约6:44", "🔓 “我多少次想聚集……但是你们不愿意”", [("阿民念派", "人有能力接受或拒绝恩典，神的拯救最终取决于人的意志"), ("改革宗", "人因罪“不愿意”，所以要负完全责任；但“若不是差我来的父吸引人，就没有人能到我这里来”（约6:44），归信全是恩典")],
  "两节经文都真：人的拒绝是真实的罪，神的吸引是有效的恩典（约6:37“凡父所赐给我的人，必到我这里来”）。", ("c", "dort", 3, 10, "这并不是因为他们用自由意志接受了基督，所以比其他同样得了充分恩典却用自由意志不接受基督的人好（那是骄傲的伯拉纠异端的主张），因此，他们能来到神面前不应归功于他们自己，而应归功于神。")),
 ("约10:11、15；约3:16", "🩸 “好牧人为羊舍命”", [("普遍救赎论", "基督为每一个人死，只是使人“可能得救”"), ("改革宗", "基督为父所赐的羊舍命，并且真实地救他们（约10:28-29）；“世人”说的是不分种族的世界，福音要向万人自由传讲")],
  "约17:9：“不为世人祈求，却为你所赐给我的人祈求”——大祭司的代求与祂的献祭范围一致。", ("c", "dort", 2, 8, "有效地从各民、各族、各国、说各种语言的人中拯救那些（而且只有那些）从永恒中就蒙拣选得救的人")),
 ("路23:43", "🕊️ “今日你要同我在乐园里”", [("炼狱说", "信徒死后还需在炼狱中洁净"), ("改革宗", "基督的血完全洁净；信徒的灵魂死后立刻与主同在（腓1:23）")],
  "一个未受洗、未行善的强盗，当天就与主同在：救恩唯独本乎恩、唯独藉信。", ("c", "hc", 57, "在我死后，不仅我的灵魂会立刻被提到基督——我的元首那里")),
 ("可10:14", "👶 “让小孩子到我这里来”", [("重洗派", "只有能自己认信的人才可受洗"), ("改革宗", "信徒的儿女同属于圣约与教会，应受圣约的记号（徒2:39）")],
  "本节不是直接讲洗礼，但显明基督对立约百姓儿女的态度：天国正是属于这样的人。", ("c", "hc", 74, "是的，因为他们与父母同属于神的圣约和教会。")),
]
def debates():
    out = ['<div class="debs">']
    for ref, t, views, key, conf in DEB:
        vs = "".join(f'<li class="{"rf" if a=="改革宗" else "ot"}"><b>{"✅" if a=="改革宗" else "🔸"} {a}</b><span>{md(b)}</span></li>' for a, b in views)
        if conf[0] == "w": q = wq(conf[1], conf[2], conf[3], conf[4])
        elif conf[1] == "dort": q = cq(("dort", conf[2], conf[3], conf[4]))
        else: q = cq((conf[1], conf[2]) + ((conf[3],) if conf[3] else ()))
        out.append(f'<details class="deb glass"><summary><span class="dref">{ref}</span><b>{t}</b></summary><ul class="dv">{vs}</ul><p class="dkey">🔑 {md(key)}</p>{q}</details>')
    out.append('</div>')
    return "".join(out)

# ---------- 9. 视频与离线动画 ----------
VIDS = [("ZUZVGw60D-E", "福音书 · 总览", "5:21", "all", "“福音”一词从以赛亚书到耶稣：好消息的内容是一位君王登基。", "与本站一致：福音的核心是基督的位格与作为。需留意：圣经工程不是认信改革宗机构，没有讲到“唯独信心称义”的法庭性用语，请对照教义页。"),
        ("AOZpAGO2DEo", "马太福音 · 上集（1–13 章）", "9:06", "mat", "家谱、登山宝训、天国的比喻：耶稣是新的摩西、大卫的子孙。", "“新摩西”与本站“五篇讲论”框架一致；律法部分请以本站“律法的成全”与海德堡第三部分（感恩）对照。"),
        ("qN7lWSE2rFU", "马太福音 · 下集（14–28 章）", "7:01", "mat", "弥赛亚被弃绝、受难、复活与大使命。", "大方向一致；赎罪的“刑罚代替”在片中讲得较淡，请对照海德堡第 37–40 问。"),
        ("QGXM9tGFJHk", "马可福音（1–16 章）", "10:17", "mrk", "“立刻”的叙事、弥赛亚秘密、十字架是王的加冕。", "与本站“受苦的仆人”主题一致；马可福音 16:9-20 的抄本问题请看马可福音页难点。"),
        ("ZJuoMEko3Ps", "路加福音 · 上集（1–9 章）", "8:59", "luk", "按次序写的历史；穷人、罪人与外邦人蒙恩。", "社会关怀是福音的果子而不是福音本身；本站以“寻找拯救失丧的人”（路19:10）为纲。"),
        ("wejDO8LuhTw", "路加福音 · 下集（10–24 章）", "8:38", "luk", "往耶路撒冷的旅程、比喻、十字架与以马忤斯。", "以马忤斯解经（路24:27）与本站「基督中心读旧约」一致。"),
        ("p2MVilLGm7M", "约翰福音 · 上集（1–12 章）", "9:19", "jhn", "道成肉身、七个神迹、“我是”与节期。", "与本站一致；约翰的“信”请对照海德堡第 21 问对真信心的定义。"),
        ("VfJLO5O8390", "约翰福音 · 下集（13–21 章）", "8:06", "jhn", "楼上讲论、大祭司的祷告、受难与复活。", "约翰福音 17 章的代求与改革宗“有效救赎”教义可对照多特信经第二项教义。")]
CH_URL = "https://www.youtube.com/@BibleProjectMandarinSimplified"
def video(v):
    vid, t, dur, g, d, rf = v
    return (f'<figure class="vid glass" data-yt="{vid}"><button type="button" class="vid-play" aria-label="播放：{esc(t)}"><img src="assets/video/{vid}.webp" alt="" width="480" height="270" loading="lazy" decoding="async"><span class="vp-ic">▶</span><span class="vp-d">{dur}</span></button>'
            f'<figcaption><b>🎬 {esc(t)}</b><small class="noref">BibleProject 圣经工程 · 官方普通话（简体）频道 · 时长 {dur} · 点击后才载入 youtube-nocookie 播放器</small><p>{md(d)}</p>'
            f'<p class="vrf">🧭 <b>改革宗对照：</b>{md(rf)}</p><p class="vlk"><a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">YouTube ↗</a> · <a href="{CH_URL}" target="_blank" rel="noopener">官方频道 ↗</a></p></figcaption></figure>')
def videos(g=None):
    vs = [v for v in VIDS if g is None or v[3] == g]
    return f'<div class="vids">{"".join(video(v) for v in vs)}</div>'
SCENES = [("🌳", "应许", "创3:15", "他要伤你的头，你要伤他的脚跟。"),
          ("⭐", "立约", "创12:3", "地上的万族都必因你得福。"),
          ("👑", "大卫之子", "撒下7:13", "我必坚定他国度的王位，直到永远。"),
          ("🕯️", "等候", "玛4:2", "必有公义的太阳出现，其光线有医治的能力。"),
          ("👶", "道成肉身", "约1:14", "道成了肉身，住在我们中间"),
          ("🕊️", "受洗受膏", "太3:17", "这是我的爱子，我所喜爱的。"),
          ("🌾", "天国临近", "可1:15", "日期满了，上帝的国近了。你们要悔改，信福音！"),
          ("✝️", "十字架", "约19:30", "成了！"),
          ("🌅", "复活", "路24:6", "他不在这里，已经复活了。"),
          ("🌍", "差遣", "太28:19", "你们要去，使万民作我的门徒")]
def story_anim():
    from rcuv import verses
    for a, t, r, d in SCENES: assert d in verses(r), (r, d)
    sc = "".join(f'<li class="sa-s" data-k="{k}"><span class="sa-ic">{a}</span><b>{esc(t)}</b><p>“{esc(d)}”</p><em>{r}</em></li>' for k, (a, t, r, d) in enumerate(SCENES))
    dots = "".join(f'<button type="button" class="sa-dot" data-k="{k}" aria-label="第 {k+1} 幕：{esc(t)}"></button>' for k, (a, t, r, d) in enumerate(SCENES))
    return (f'<figure class="sa glass" aria-roledescription="动画"><div class="sa-stage"><div class="sa-glow"></div><ol class="sa-list">{sc}</ol></div>'
            f'<div class="sa-bar"><button type="button" class="sa-prev btn sm" aria-label="上一幕">⏮</button><button type="button" class="sa-play btn sm" aria-pressed="false">▶ 播放</button><button type="button" class="sa-next btn sm" aria-label="下一幕">⏭</button><span class="sa-dots">{dots}</span></div>'
            '<div class="sa-prog"><i></i></div><figcaption>自制离线动画（无需网络）：十幕看懂“从应许到成全”。点经文出处可弹出和合本修订版。</figcaption></figure>')

# ---------- 10. 必背钥节 ----------
KEYV = [("mat", "太1:21", "名字就是使命"), ("mat", "太5:17", "成全，不是废掉"), ("mat", "太11:28", "安息的邀请"), ("mat", "太16:16", "认信的磐石"), ("mat", "太28:18-20", "大使命"),
        ("mrk", "可1:15", "福音的总纲"), ("mrk", "可8:34", "门徒的道路"), ("mrk", "可10:45", "全书钥节"), ("mrk", "可15:39", "外邦人的认信"),
        ("luk", "路2:11", "救主降生"), ("luk", "路4:18-19", "拿撒勒宣言"), ("luk", "路19:10", "全书钥节"), ("luk", "路24:27", "基督中心读经"),
        ("jhn", "约1:14", "道成肉身"), ("jhn", "约1:29", "神的羔羊"), ("jhn", "约3:16", "福音中的福音"), ("jhn", "约11:25", "复活与生命"), ("jhn", "约14:6", "唯一的道路"), ("jhn", "约20:31", "全书目的")]
def keyverses():
    from rcuv import verses
    cols = {"mat": ("👑 马太", "var(--gold)"), "mrk": ("🦁 马可", "var(--coral)"), "luk": ("🩺 路加", "var(--green)"), "jhn": ("🦅 约翰", "var(--blue)")}
    out = ['<div class="kvtools"><button type="button" class="btn sm" id="kvall">👁️ 全部显示</button><button type="button" class="btn sm" id="kvnone">🙈 全部遮住</button><span class="note">先看出处与钩子默背，再点卡片对答案；出处可点开和合本修订版。</span></div><div class="kvg">']
    for g, r, h in KEYV:
        n, c = cols[g]; t = verses(r)
        out.append(f'<div class="kvc" style="--c:{c}" tabindex="0" role="button" aria-pressed="false"><div class="kvh"><small>{n}</small><b>{r}</b><em>@@{esc(h)}@@</em></div><p class="kvt">{esc(t)}</p></div>')
    out.append('</div>')
    return md_fix("".join(out))
def md_fix(s): return re.sub(r'@@(.+?)@@', r'<span class="mem">\1</span>', s)

def media_page():
    b = ['<h2 id="v1">🎞️ 十幕动画：从应许到成全</h2><p class="note">' + md("一分钟看懂四福音在整本圣经中的位置：**应许 → 立约 → 大卫之子 → 等候 → 道成肉身 → 受膏 → 天国临近 → 十字架 → 复活 → 差遣**。按 ▶ 自动播放，也可点圆点跳到任何一幕。") + '</p>' + story_anim()]
    b.append('<h2 id="v2">🎬 视频导读：BibleProject 官方普通话</h2><div class="callout c-warn"><b>🧭 观看原则</b><p>' + md("只嵌入用 YouTube oEmbed 核实过、可嵌入的**官方频道**视频；封面存在本站，**点击后才载入** youtube-nocookie 播放器，不自动播放、不拖慢页面。圣经工程（BibleProject）是跨宗派机构，**不是认信改革宗**：动画适合抓全书结构，教义请以本站与三项联合信条为准，每段都附有“改革宗对照”。") + '</p></div>')
    groups = [("v2a", "📖 总览", None), ("v2b", "👑 马太福音", "mat"), ("v2c", "🦁 马可福音", "mrk"), ("v2d", "🩺 路加福音", "luk"), ("v2e", "🦅 约翰福音", "jhn")]
    for hid, t, g in groups:
        vs = [v for v in VIDS if (v[3] == "all" if g is None else v[3] == g)]
        b.append(f'<h3 id="{hid}">{t}</h3><div class="vids">{"".join(video(v) for v in vs)}</div>')
    return "".join(b)
