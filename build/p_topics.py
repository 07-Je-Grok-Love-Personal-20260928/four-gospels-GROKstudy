# -*- coding: utf-8 -*-
from common import md, esc, cq

def _svg_beatitudes():
    steps = [
        ("1", "虚心的人", "灵里贫穷 · 承认破产", "#60a5fa"),
        ("2", "哀恸的人", "为罪忧伤 · 仰望安慰", "#818cf8"),
        ("3", "温柔的人", "谦卑伏神 · 承受地土", "#a78bfa"),
        ("4", "饥渴慕义", "渴慕基督 · 必得饱足", "#c084fc"),
        ("5", "怜恤人", "蒙恩施怜 · 反映父心", "#34d399"),
        ("6", "清心的人", "内心专一 · 必得见神", "#2dd4bf"),
        ("7", "使人和睦", "传扬和好 · 神的儿女", "#fbbf24"),
        ("8", "为义受逼迫", "忠心跟随 · 天国是他们", "#fb7185"),
    ]
    out = [
        '<div class="svgwrap glass reveal"><svg viewBox="0 0 880 260" role="img" aria-label="八福双翼结构图：内在渴慕与恩典流露">',
        '<rect x="14" y="14" width="414" height="232" rx="14" fill="rgba(96,165,250,0.08)" stroke="rgba(96,165,250,0.35)" stroke-width="1.5"/>',
        '<rect x="452" y="14" width="414" height="232" rx="14" fill="rgba(52,211,153,0.08)" stroke="rgba(52,211,153,0.35)" stroke-width="1.5"/>',
        '<text x="221" y="38" text-anchor="middle" fill="var(--acc)" font-size="14" font-weight="700">前半（1–4福）：向神倒空 · 认识己罪与渴慕恩典</text>',
        '<text x="659" y="38" text-anchor="middle" fill="var(--grn)" font-size="14" font-weight="700">后半（5–8福）：蒙恩流露 · 向人显明天国品格</text>',
    ]
    for i, (n, t, s, col) in enumerate(steps):
        col_x = 28 if i < 4 else 466
        row_y = 54 + (i % 4) * 46
        out.append(f'<rect x="{col_x}" y="{row_y}" width="386" height="38" rx="10" fill="var(--card)" stroke="{col}" stroke-width="1.5"/>')
        out.append(f'<circle cx="{col_x+22}" cy="{row_y+19}" r="12" fill="{col}"/>')
        out.append(f'<text x="{col_x+22}" y="{row_y+23}" text-anchor="middle" fill="#0b1226" font-size="12" font-weight="800">{n}</text>')
        out.append(f'<text x="{col_x+44}" y="{row_y+23}" fill="var(--ink)" font-size="13.5" font-weight="700">{t}</text>')
        out.append(f'<text x="{col_x+156}" y="{row_y+23}" fill="var(--muted)" font-size="12">{s}</text>')
    out.append('<text x="440" y="256" text-anchor="middle" fill="var(--muted)" font-size="11.5">首尾呼应（第1福与第8福）：「因为天国是他们的」——全是恩典的应许</text>')
    out.append('</svg></div>')
    return "".join(out)

def _svg_fulfill():
    nodes = [
        (24, "创世记", "女人后裔伤蛇头", "创3:15 · 创12:3", "#f59e0b"),
        (194, "摩西五经", "逾越羔羊与更美先知", "出12 · 申18:15", "#38bdf8"),
        (364, "大卫与诗篇", "受膏君王与受苦义人", "撒下7 · 诗22 · 诗110", "#a78bfa"),
        (534, "先知书", "童女怀孕与受苦仆人", "赛7:14 · 赛53 · 亚9:9", "#fb7185"),
        (704, "四福音成全", "道成肉身 · 十架 · 复活", "太1:22 · 路24:44 · 约19:30", "#34d399"),
    ]
    out = ['<div class="svgwrap glass reveal"><svg viewBox="0 0 880 156" role="img" aria-label="旧约弥赛亚预言到四福音成全流程图">']
    for i, (x, t, sub, ref, col) in enumerate(nodes):
        out.append(f'<rect x="{x}" y="22" width="152" height="104" rx="14" fill="var(--card)" stroke="{col}" stroke-width="2"/>')
        out.append(f'<rect x="{x}" y="22" width="152" height="28" rx="14" fill="{col}" fill-opacity="0.22"/>')
        out.append(f'<text x="{x+76}" y="41" text-anchor="middle" fill="var(--ink)" font-size="13" font-weight="800">{t}</text>')
        out.append(f'<text x="{x+76}" y="76" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="600">{sub}</text>')
        out.append(f'<text x="{x+76}" y="106" text-anchor="middle" fill="var(--muted)" font-size="11">{ref}</text>')
        if i < len(nodes) - 1:
            ax = x + 154
            out.append(f'<line x1="{ax}" y1="74" x2="{ax+14}" y2="74" stroke="var(--acc)" stroke-width="2.5"/>')
            out.append(f'<polygon points="{ax+14},69 {ax+20},74 {ax+14},79" fill="var(--acc)"/>')
    out.append('</svg></div>')
    return "".join(out)

def _svg_olivet():
    return (
        '<div class="svgwrap glass reveal"><svg viewBox="0 0 880 210" role="img" aria-label="橄榄山讲论双重地平线示意图">'
        '<line x1="50" y1="168" x2="830" y2="168" stroke="var(--muted)" stroke-width="2"/>'
        '<circle cx="95" cy="168" r="8" fill="#60a5fa"/>'
        '<text x="95" y="192" text-anchor="middle" fill="var(--ink)" font-size="12" font-weight="700">主后30年</text>'
        '<text x="95" y="148" text-anchor="middle" fill="var(--muted)" font-size="11.5">橄榄山发问</text>'
        '<path d="M180,168 L315,72 L450,168 Z" fill="rgba(251,191,36,0.16)" stroke="#fbbf24" stroke-width="2"/>'
        '<text x="315" y="58" text-anchor="middle" fill="#fbbf24" font-size="13.5" font-weight="800">近景山峰：主后70年圣殿被毁</text>'
        '<text x="315" y="120" text-anchor="middle" fill="var(--ink)" font-size="12">太24:1–28 · 犹太战争</text>'
        '<text x="315" y="140" text-anchor="middle" fill="var(--muted)" font-size="11.5">旧约圣殿礼仪彻底终结</text>'
        '<path d="M470,168 L665,36 L825,168 Z" fill="rgba(167,139,250,0.16)" stroke="#a78bfa" stroke-width="2"/>'
        '<text x="665" y="24" text-anchor="middle" fill="#a78bfa" font-size="13.5" font-weight="800">远景高峰：基督荣耀再来与末日审判</text>'
        '<text x="665" y="96" text-anchor="middle" fill="var(--ink)" font-size="12">太24:29–25:46 · 无人知那时辰</text>'
        '<text x="665" y="118" text-anchor="middle" fill="var(--muted)" font-size="11.5">警醒忠心 · 善恶终极分别 · 新天新地</text>'
        '<line x1="95" y1="162" x2="315" y2="76" stroke="var(--acc)" stroke-width="1.5" stroke-dasharray="5 4"/>'
        '<line x1="95" y1="162" x2="665" y2="40" stroke="var(--acc)" stroke-width="1.5" stroke-dasharray="5 4"/>'
        '<text x="485" y="192" text-anchor="middle" fill="var(--muted)" font-size="11.5">先知透视：两座山峰在远处看来重叠，其间是福音传遍万邦的教会时代</text>'
        '</svg></div>'
    )

def build():
    b = []

    # 一、登山宝训与天国伦理
    b.append('<h2 id="t-sermon">⛰️ 登山宝训与天国伦理</h2>')
    b.append('<h3 id="t-sermon-pos">📜 圣约中的位置：恩典先于命令</h3>')
    b.append('<div class="card glass reveal"><p>' + md(
        "读{{太5:1-7:29}}最常见的误区，是把它读成「~~靠好行为进天国的新律法主义~~」，或「~~只留到千禧年才实行的崇高理想~~」。"
        "欧陆改革宗指出：^^登山宝训是天国君王赐给已经蒙恩进入天国之子民的约中伦理^^。"
        "结构本身就是证据：耶稣先在{{太5:3-12}}宣告八福的**恩典身份**，在{{太5:13-16}}宣告「你们是世上的盐和光」，随后才在{{太5:17-20}}阐明律法的成全与天国子民当行的义。"
        "律法在登山宝训中同时发挥两重功用：**知罪之镜**——击碎一切靠外在规条自义的幻想；**感恩之规**——引导重生者在圣灵里活出天父的性情（{{太5:48}}）。"
    ) + '</p></div>')
    b.append(cq(("hc", 115)))
    b.append(cq(("hc", 91)))

    b.append('<h3 id="t-beat">✨ 八福双翼结构：倒空与流露</h3>')
    b.append(_svg_beatitudes())
    b.append('<div class="card glass reveal"><p>' + md(
        "八福不是八种不同性格的人，而是**每一位天国子民完整生命的两面**："
        "前半（{{太5:3-6}}）是向着神的倒空与渴慕，承认自己在神面前灵里破产、为罪哀恸、谦卑温柔、饥渴慕义；"
        "后半（{{太5:7-10}}）是蒙恩之后向着人的流露，怜恤人、内心清洁、使人和睦、甚至甘心为义受逼迫。"
        "@@首尾都以「因为天国是他们的」封口@@，证明整段八福从头到尾都是主权恩典的赐予。"
    ) + '</p></div>')

    b.append('<h3 id="t-antithesis">⚖️ 六个「只是我告诉你们」：直击内心的律法精义</h3>')
    anti = [
        ("杀人 → 动怒与辱骂", "太5:21-26", "法利赛人只把第六诫缩小为「没有动手流血」；基督直指怨恨、轻蔑与不肯和好就是心里的杀人。"),
        ("奸淫 → 动淫念", "太5:27-30", "第七诫不仅禁止肉体越轨，更鉴察眼目与心怀的贪恋；面对罪恶必须「宁可壮士断腕」地治死。"),
        ("休妻 → 恢复创世婚约", "太5:31-32", "摩西因人心刚硬准许写休书，基督却把婚姻带回创世记一男一女终身盟约的起初设立。"),
        ("起誓 → 诚实如一", "太5:33-37", "犹太传统借区分「指天/指殿」来钻空子；天国子民活在神面前，是就说是，不是就说不是。"),
        ("以眼还眼 → 舍己宽容", "太5:38-42", "旧约「以眼还眼」原是法庭限制私刑的量刑上限，却被滥用为私人报复；门徒当放弃个人报复权。"),
        ("恨仇敌 → 爱仇敌", "太5:43-48", "旧约从未命令「恨仇敌」；基督呼召门徒效法天父普遍恩典的慈爱，为逼迫者祷告。"),
    ]
    arows = "".join(f'<tr><td><b>{esc(a)}</b></td><td>{md("{{"+r+"}}")}</td><td>{md(d)}</td></tr>' for a, r, d in anti)
    b.append(f'<div class="tbl"><table><thead><tr><th>对照主题</th><th>经文</th><th>律法精义与改革宗解析</th></tr></thead><tbody>{arows}</tbody></table></div>')

    b.append('<h3 id="t-prayer">🙏 主祷文与海德堡要理问答对照</h3>')
    prays = [
        ("序言", "我们在天上的父", "太6:9", "主日46 · 第120–121问", "因基督的缘故称神为父，唤起孩子般的敬畏与信靠，不把神想得渺小。"),
        ("第一祈求", "愿人都尊你的名为圣", "太6:9", "主日47 · 第122问", "求神使我们正确认识祂，并在一切思想言行中荣耀颂赞祂的名。"),
        ("第二祈求", "愿你的国降临", "太6:10", "主日48 · 第123问", "求神用话语和圣灵管理我们、兴旺教会、败坏魔鬼作为，直到完美神国来到。"),
        ("第三祈求", "愿你的旨意行在地上，如同行在天上", "太6:10", "主日49 · 第124问", "舍弃己意，甘心乐意且忠心顺服神唯一良善的旨意，如同天使一样。"),
        ("第四祈求", "我们日用的饮食，今日赐给我们", "太6:11", "主日50 · 第125问", "承认一切肉身所需都单单出于神，离了神的赐福，人的劳苦毫无益处。"),
        ("第五祈求", "免我们的债，如同我们免了人的债", "太6:12", "主日51 · 第126问", "因基督宝血涂抹我们的罪债，并以饶恕邻舍为蒙恩的明证。"),
        ("第六祈求", "不叫我们遇见试探，救我们脱离凶恶", "太6:13", "主日52 · 第127问", "承认自己软弱，单靠圣灵大能抵挡魔鬼、世界与肉体三仇敌，直到完全得胜。"),
        ("结语颂赞", "因为国度、权柄、荣耀，全是你的，直到永远。阿们", "太6:13", "主日52 · 第128–129问", "祷告的把握不在我们自己，而在神的权能与荣耀；「阿们」意为「诚心所愿，必定成就」。"),
    ]
    prows = "".join(f'<tr><td><b>{esc(k)}</b></td><td>{esc(t)}</td><td>{md("{{"+r+"}}")}</td><td><span class="badge">{esc(ld)}</span></td><td>{esc(d)}</td></tr>' for k, t, r, ld, d in prays)
    b.append(f'<div class="tbl"><table><thead><tr><th>段落</th><th>主祷文</th><th>出处</th><th>海德堡对照</th><th>核心要义</th></tr></thead><tbody>{prows}</tbody></table></div>')
    b.append(cq(("hc", 116)))
    b.append(cq(("hc", 120)))
    b.append(cq(("hc", 122)))
    b.append(cq(("hc", 123)))

    # 二、弥赛亚预言与旧约应验总谱
    b.append('<h2 id="t-prophecy">📜 福音书中的旧约应验总谱</h2>')
    b.append('<h3 id="t-prop-3">🔎 改革宗看「应验」的三层深度</h3>')
    b.append('<div class="g3">'
             '<article class="card glass reveal"><h4>1. 直接预言应验</h4><p>' + md("旧约先知直接指向弥赛亚的降生地点、身份与受苦细节，如伯利恒（{{弥5:2}} → {{太2:5-6}}）与谦和骑驴进城（{{亚9:9}} → {{太21:4-5}}）。") + '</p></article>'
             '<article class="card glass reveal"><h4>2. 救赎历史预表</h4><p>' + md("以色列的历史本身是基督的影子：出埃及（{{何11:1}} → {{太2:15}}）与旷野四十日试探，都在**真以色列耶稣**身上达到真实的高潮。") + '</p></article>'
             '<article class="card glass reveal"><h4>3. 礼仪祭祀成全</h4><p>' + md("圣殿、祭司、逾越节羔羊与赎罪祭都是影儿，实体却是基督（{{约1:29}}；{{约2:19-21}}）。影儿停止，真理与精髓永远留在基督里。") + '</p></article>'
             '</div>')
    b.append(_svg_fulfill())
    b.append(cq(("bc", 25)))

    b.append('<h3 id="t-prop-tbl">📋 十二处核心弥赛亚预言与四福音应验总表</h3>')
    props = [
        ("女人后裔伤蛇头", "创3:15", "太1:21；约12:31", "原福音：基督降生、十架击碎撒但权势"),
        ("万族因后裔得福", "创12:3", "太1:1；太28:19", "亚伯拉罕之约的普世福音使命"),
        ("逾越节无残疾羔羊", "出12:46", "约1:29；约19:36", "骨头一根也不折断，宝血遮盖审判"),
        ("像摩西的大先知", "申18:15", "约6:14；路9:35", "天父宣告「你们要听从祂」"),
        ("大卫永远的宝座", "撒下7:12-16", "路1:32-33；太21:9", "大卫之约在基督永存的国度里成全"),
        ("受膏的君王与神子", "诗2:7", "太3:17；可1:11", "受洗与登山变像时天父亲自印证"),
        ("被弃扎手与拈阄分衣", "诗22:1-18", "太27:35；可15:34", "十架呼喊与兵丁分衣的精确应验"),
        ("永远为祭司的得胜之王", "诗110:1-4", "太22:44；可14:62", "大卫称祂为主，坐在全能者右边"),
        ("童女怀孕生以马内利", "赛7:14", "太1:22-23", "神与人同在：道成肉身的圣约高峰"),
        ("受苦仆人担当众罪", "赛53:4-12", "太8:17；可10:45；路22:37", "代替罪人受刑、作多人的赎价"),
        ("伯利恒出永恒掌权者", "弥5:2", "太2:5-6；路2:4-7", "大卫之城降生，其根源从太初就有"),
        ("谦和之王与被扎之主", "亚9:9；亚12:10", "太21:5；约19:37", "棕枝主日进城与十架肋旁被扎"),
    ]
    prrows = "".join(
        f'<tr><td><b>{esc(t)}</b></td><td>{md("；".join("{{"+x.strip()+"}}" for x in ot.split("；")))}</td>'
        f'<td>{md("；".join("{{"+x.strip()+"}}" for x in nt.split("；")))}</td><td>{esc(m)}</td></tr>'
        for t, ot, nt, m in props
    )
    b.append(f'<div class="tbl"><table><thead><tr><th>预言主题</th><th>旧约应许</th><th>四福音成全</th><th>圣约与神学意义</th></tr></thead><tbody>{prrows}</tbody></table></div>')

    # 三、橄榄山讲论与改革宗末世观
    b.append('<h2 id="t-olivet">🕯️ 橄榄山讲论与改革宗末世观</h2>')
    b.append('<h3 id="t-olivet-2">🔭 双重地平线：主后 70 年与末日再来</h3>')
    b.append(_svg_olivet())
    b.append('<div class="card glass reveal"><p>' + md(
        "门徒在{{太24:3}}同时问了两个问题：「什么时候有这些事（圣殿被毁）？你降临和世界的末了有什么预兆？」"
        "正统改革宗用**先知透视的双重地平线**来读{{太24:1-25:46}}："
        "一方面，耶稣真实预告了==主后 70 年罗马围城与圣殿被毁==（{{太24:15-22}}；{{路21:20-24}}），这是旧约圣殿礼仪终结的历史审判，也是末日大审判的预演；"
        "另一方面，主在{{太24:29-31}}与{{太25:31-46}}把视线推向历史终极——^^基督在荣耀中有形有体地再来、死人复活与万民受审^^。"
        "因此，我们既拒绝「~~把全章切割给未来犹太七年大灾难的时期论~~」，也拒绝「~~宣称主再来已在主后 70 年完全应验的极端已过论~~」。"
    ) + '</p></div>')

    b.append('<h3 id="t-olivet-p">⏳ 太 24–25 五个警醒比喻总览</h3>')
    olvs = [
        ("无花果树发嫩长叶", "太24:32-35", "辨明时代兆头，确信主的话永不废去"),
        ("忠心有见识的仆人", "太24:45-51", "不在主延迟时松懈欺压人，而在本分上忠心按时分粮"),
        ("十个童女", "太25:1-13", "不可只凭外在宗教身份，须有真信心与圣灵的预备"),
        ("按才干受托", "太25:14-30", "神所托付的恩赐与机会当忠心经营，不可因惧怕懒惰埋藏"),
        ("绵羊与山羊", "太25:31-46", "真信心必借爱主最小的弟兄显明出来；末日审判是永生与永刑的终极分别"),
    ]
    orows = "".join(f'<tr><td><b>{esc(t)}</b></td><td>{md("{{"+r+"}}")}</td><td>{esc(d)}</td></tr>' for t, r, d in olvs)
    b.append(f'<div class="tbl"><table><thead><tr><th>比喻</th><th>经文</th><th>对今日教会的警醒</th></tr></thead><tbody>{orows}</tbody></table></div>')

    b.append('<h3 id="t-olivet-c">🕊️ 末世论的核心不是算日期，而是得安慰</h3>')
    b.append('<div class="card glass reveal"><p>' + md(
        "主明言「那日子、那时辰，没有人知道」（{{太24:36}}），为的是叫教会**不沉迷推算日期，而在每日忠心中仰望归来**。"
        "改革宗末世观最深的牧养力量在于：++那位将要降临审判活人死人的大审判官，正是曾代替我们受审、在十字架上担当我们一切咒诅的救主基督++。"
    ) + '</p></div>')
    b.append(cq(("hc", 52)))
    b.append(cq(("bc", 37, "最后，我们相信，正如圣经所说的，当主所定的那日子、那时辰来到时——那日子、那时辰无人知道，当被选的人数添满时，我们的主耶稣基督将在大荣耀和威严中，有形有体地从天降临，正如他升天时那样（徒1:11）。他将宣告自己是审判活人死人的主，并用火焚烧这个旧世界，使之洁净。")))

    b.append('<p class="note">本页「核心专题」整合登山宝训、弥赛亚预言应验与橄榄山讲论三组跨卷专题，所有海德堡要理问答与比利时信条引文均逐字取自 ccifellowship.org。</p>')
    return "".join(b)
