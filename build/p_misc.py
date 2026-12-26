# -*- coding: utf-8 -*-
from common import md, esc, cq, verse_card, VER, DATE, CREEDS, LEGEND, NAV_GROUPS

def orbit(eps):
    pos=[(300,78),(522,300),(300,522),(78,300)]
    s=['<figure class="orbitf"><svg class="orbit" viewBox="0 0 600 600" role="img" aria-label="一位基督，四重见证"><defs><radialGradient id="ob-c"><stop offset="0" stop-color="#fff3c4"/><stop offset=".6" stop-color="#ffc94a"/><stop offset="1" stop-color="#f59e0b"/></radialGradient></defs>',
       '<circle cx="300" cy="300" r="222" class="ring r1"/><circle cx="300" cy="300" r="150" class="ring r2"/>']
    for (x,y),e in zip(pos,eps): s.append(f'<line x1="300" y1="300" x2="{x}" y2="{y}" stroke="{e["col"]}" class="ray"/>')
    s.append('<circle cx="300" cy="300" r="92" fill="url(#ob-c)" class="core"/><text x="300" y="292" text-anchor="middle" class="ct1">✝️ 耶稣基督</text><text x="300" y="322" text-anchor="middle" class="ct2">一位基督 · 四重见证</text>')
    for k,((x,y),e) in enumerate(zip(pos,eps)):
        s.append(f'<a href="{e["fn"]}" class="onode" style="--d:{k*-1.5}s"><g><circle cx="{x}" cy="{y}" r="62" fill="{e["col"]}" fill-opacity=".22" stroke="{e["col"]}" stroke-width="3"/><text x="{x}" y="{y-14}" text-anchor="middle" class="oi">{e["ic"]}</text><text x="{x}" y="{y+14}" text-anchor="middle" class="on1">{e["n"][:2]}</text><text x="{x}" y="{y+36}" text-anchor="middle" class="on2">{esc(e["port"])}</text></g></a>')
    s.append('</svg><figcaption>'+md("**马太**：应验旧约的王 · **马可**：受苦的仆人 · **路加**：万人的救主 · **约翰**：成了肉身的神子——@@四幅画像，一位基督@@。")+'</figcaption></figure>')
    return "".join(s)

def _svg_covenant_arc():
    steps = [
        (16, "创3:15", "原福音", "女人后裔伤蛇头", "#f59e0b"),
        (160, "创12:3", "亚伯拉罕之约", "万族因后裔得福", "#38bdf8"),
        (304, "出19–24", "摩西之约", "律法献祭预表基督", "#a78bfa"),
        (448, "撒下7", "大卫之约", "永存宝座与受膏王", "#fb7185"),
        (592, "耶31:31", "新约应许", "律法刻心 · 罪得赦免", "#2dd4bf"),
        (736, "四福音", "基督成全", "道成肉身 · 十架复活", "#34d399"),
    ]
    out = ['<div class="svgwrap glass reveal"><svg viewBox="0 0 880 148" role="img" aria-label="从伊甸应许到四福音成全的圣约主线">']
    for i, (x, ref, t, sub, col) in enumerate(steps):
        out.append(f'<rect x="{x}" y="18" width="128" height="108" rx="12" fill="var(--card)" stroke="{col}" stroke-width="1.8"/>')
        out.append(f'<rect x="{x}" y="18" width="128" height="24" rx="12" fill="{col}" fill-opacity="0.22"/>')
        out.append(f'<text x="{x+64}" y="34" text-anchor="middle" fill="var(--ink)" font-size="11.5" font-weight="800">{ref}</text>')
        out.append(f'<text x="{x+64}" y="68" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="700">{t}</text>')
        out.append(f'<text x="{x+64}" y="96" text-anchor="middle" fill="var(--muted)" font-size="10.8">{sub}</text>')
        if i < len(steps) - 1:
            ax = x + 129
            out.append(f'<line x1="{ax}" y1="72" x2="{ax+10}" y2="72" stroke="var(--acc)" stroke-width="2"/>')
            out.append(f'<polygon points="{ax+10},67 {ax+15},72 {ax+10},77" fill="var(--acc)"/>')
    out.append('</svg></div>')
    return "".join(out)

def index(eps):
    b = []
    b.append('<h2 id="i1">✝️ 为何是四卷，而非一卷？</h2>')
    b.append('<h3 id="i1a">🧭 四重见证的圣约意义</h3>')
    b.append('<div class="g2">'
             '<article class="card glass reveal"><h4>一位基督的丰满超过单一视角</h4><p>' + md(
                 "旧约律法确立「要凭两三个人的口作见证，才可定案」（{{申19:15}}）。神没有只赐下一本单声道的基督传记，而是默示**四卷彼此印证又各有焦点的福音书**，让我们从君王、仆人、人子与神子四面仰望同一位救主。"
             ) + '</p></article>'
             '<article class="card glass reveal"><h4>早期教会为何拒绝只留合参</h4><p>' + md(
                 "主后二世纪他提安曾把四卷融合成单一叙述，但大公教会坚持保留四卷原貌：^^四卷福音书不是彼此矛盾的草稿，而是圣灵针对不同受众与救赎侧面所绘制的四幅互补肖像^^。"
             ) + '</p></article>'
             '</div>')

    b.append('<h3 id="i1b">🌟 一位基督，四幅肖像</h3>')
    b.append(orbit(eps))
    b.append('<div class="bgrid g4">' + "".join(
        f'<a class="bk glass reveal" href="{e["fn"]}" style="--gc:{e["col"]}"><span class="bi">{e["ic"]}</span><b>{e["n"]}</b><small>{e["port"]} · {e["kw"]} · {e["ch"]} 章</small></a>'
        for e in eps) + '</div>')

    rows = "".join(
        f'<tr style="--gc:{e["col"]}"><td><a href="{e["fn"]}">{e["ic"]} {e["n"]}</a></td><td>{esc(e["port"])}</td><td><b class="kwt">{e["kw"]}</b></td><td>{md("{{"+e["kv"]+"}}")}</td><td>{esc(e["aud"])}</td><td>{md(e["date"])}</td><td>{esc(e["sym"])}</td></tr>'
        for e in eps)
    b.append(f'<h3 id="i1c">📋 一表看全四卷福音书</h3><div class="tbl"><table><thead><tr><th>书卷</th><th>耶稣的画像</th><th>钥字</th><th>钥节</th><th>读者</th><th>时间</th><th>传统象征</th></tr></thead><tbody>{rows}</tbody></table></div>')

    b.append('<h2 id="i2">🤝 福音书在圣约历史中的枢纽</h2>')
    b.append('<h3 id="i2a">🌊 从伊甸应许到基督成全</h3>')
    b.append(_svg_covenant_arc())
    b.append('<div class="card glass reveal"><p>' + md(
        "四福音书不是凭空冒出的新宗教开端，而是==整本旧约恩典之约的实体成全==。"
        "创世记伊甸园里的原福音（{{创3:15}}）、亚伯拉罕之约的万族蒙福（{{创12:3}}）、摩西律法与圣殿献祭的预表、大卫永存宝座的应许（{{撒下7:12-16}}）以及众先知所宣告的新约（{{耶31:31-34}}），全部在拿撒勒人耶稣的降生、顺服、十字架代赎与复活中化为历史事实（{{路24:44}}）。"
    ) + '</p></div>')
    b.append(cq(("hc", 19)))

    b.append('<h3 id="i2b">🔑 欧陆改革宗读福音书的三把钥匙</h3>')
    b.append('<div class="g3">'
             '<article class="card glass reveal"><h4>罪 · 救赎 · 感恩</h4><p>' + md("海德堡要理问答的三段主线贯穿四福音：福音书先以律法的真义与人的悖逆显明我们的**愁苦与破产**，再以基督的代赎与复活宣告白白的**救赎**，最后呼召门徒背起十字架活出**感恩的顺服**。") + '</p></article>'
             '<article class="card glass reveal"><h4>先知 · 祭司 · 君王</h4><p>' + md("耶稣作为受膏者「基督」同时承担三重职分：作为**大先知**启示父的旨意（{{约1:18}}），作为**大祭司**献上自己作挽回祭（{{可10:45}}），作为**永远君王**以话语和圣灵治理并护卫教会（{{太28:18-20}}）。") + '</p></article>'
             '<article class="card glass reveal"><h4>已然与未然的神国</h4><p>' + md("基督的降临与复活已经把==神的国带进历史==（{{太12:28}}；{{路17:21}}），但国度的完全彰显仍等候祂荣耀再来。信徒活在两世代之间，既有确据，又警醒盼望。") + '</p></article>'
             '</div>')

    b.append('<h3 id="i2c">✨ 四福音共同的目的句</h3>')
    b.append(verse_card("约20:31"))
    b.append('<p class="note">' + md("约翰福音 20:31 概括了四卷福音书共同的写作目的：认识耶稣是**基督、神的儿子**，并因信祂的名得生命。") + '</p>')

    b.append('<h2 id="i3">🗂️ 全站六大研读板块</h2>')
    gcards = []
    for gn, gi, gname, items in NAV_GROUPS:
        lis = "".join(f'<li><a href="{h}"><span class="pn">{pn}</span> {ic} <b>{esc(t)}</b> <small>{esc(sub)}</small></a></li>' for pn, h, ic, t, sub in items)
        gcards.append(f'<article class="card glass reveal grp-card"><h3>{gn} {gi} {esc(gname)}</h3><ul class="grp-list">{lis}</ul></article>')
    b.append(f'<div class="g2">{"".join(gcards)}</div>')
    return "".join(b)

def guide(eps):
    b = []
    b.append('<div class="intro2 glass reveal"><p>' + md(
        "本页收纳本站的学习路线、全书思维导图与阅读工具说明，供首次使用或系统复习时随时查阅。日常学习可直接从首页 **四福音书** 或顶部六组编号导航进入各专题。"
    ) + '</p></div>')
    b.append('<h2 id="g1">🛤️ 七步系统学习路线</h2>')
    b.append('<div class="flow">' + "".join(
        f'<a class="fstep" href="{h}"><span class="n">{k+1}</span>{t}</a>' + ('<i class="farr">➜</i>' if k < 6 else '')
        for k, (h, t) in enumerate([
            ("bible.html", "圣经与圣约：福音书在救赎历史中的位置"),
            ("history.html", "历史、年代轴、文化区域与地图"),
            ("mark.html", "逐卷深读（建议先读马可，再读马太、路加、约翰）"),
            ("synoptic.html", "对观问题、福音和谐、比喻神迹与受难周"),
            ("topics.html", "核心专题：登山宝训、弥赛亚应验与橄榄山末世观"),
            ("doctrine.html", "十大教义主题、三大信经背诵与对比"),
            ("memory.html", "口诀、闪卡、钥节填空、错题本与十幕动画"),
        ])) + '</div>')

    b.append('<h2 id="g2">🌳 四福音总思维导图</h2>')
    br = "".join(
        f'<li style="--gc:{e["col"]}"><a href="{e["fn"]}" class="mt-b">{e["ic"]} {e["n"]} · <b>{e["kw"]}</b></a><ul>'
        + "".join(f'<li><span>{t}</span></li>' for _, t, _ in e["ol"][:4]) + '</ul></li>'
        for e in eps)
    b.append(f'<div class="mtree glass reveal"><div class="mt-root">✝️ 一位基督 · 四重见证</div><ul class="mt-l1">{br}</ul></div>')

    b.append('<h2 id="g3">🎨 阅读工具与标注体系</h2>')
    b.append('<div class="g2">'
             '<article class="card glass reveal"><h3>📑 目录与全站导航</h3><p>' + md("顶栏按 **①–⑥** 六组编号分类展开，点击任意组名即可直达全部 16 页；左侧目录支持 **1级 / 2级 / 3级 / 全部** 一键展开、关键词筛选与拖动调宽，按快捷键 T 可随时显隐。") + '</p></article>'
             '<article class="card glass reveal"><h3>📖 和合本修订版经文弹出</h3><p>' + md("全站每一处圣经经文引用（如 {{约3:16}}）均可点击弹出 **中文和合本修订版** 离线经文，再次点击、点击空白处或按 Esc 即收起。") + '</p></article>'
             '<article class="card glass reveal"><h3>🧩 五模式图标记忆地图</h3><p>' + md("全站每页开头均配有五模式图标记忆地图，支持一屏图块、完整标题、结构、圣约脉络与关键词谱五种视图切换，并可点击 **▶ 串讲** 顺序高亮记忆。") + '</p></article>'
             '<article class="card glass reveal"><h3>🔍 搜索、明暗主题与重点标记</h3><p>' + md("点击顶栏 🔍（或按 /）可全站即时搜索；点击 🖍️（或按 M）可切换彩色重点标记；点击 🌗 可切换星空深蓝与暖纸浅色双主题。") + '</p></article>'
             '</div>')
    lrows = "".join(f'<tr><td>{md(m)}</td><td><b>{esc(t)}</b></td><td>{esc(d)}</td></tr>' for _, t, m, d in LEGEND)
    b.append(f'<h3 id="g3a">🖍️ 八种统一视觉标注一览</h3><div class="tbl"><table><thead><tr><th>样式</th><th>类别</th><th>含义</th></tr></thead><tbody>{lrows}</tbody></table></div>')
    return "".join(b)

def sources(stats):
    S=[("信经与信条（逐字引用来源）",[("CCI 使徒信经",CREEDS["apostles"]["url"]),("CCI 尼西亚信经",CREEDS["nicene"]["url"]),("CCI 亚他那修信经",CREEDS["athanasian"]["url"]),("CCI 海德堡要理问答","https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism"),("CCI 比利时信条","https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession"),("CCI 多特信经","https://ccifellowship.org/books/book-of-praise/confessions/canons-of-dort")]),
       ("CCI 讲道（本站逐字节录）",[("神的道（约1:1-18）","https://ccifellowship.org/sermons/text/99"),("法利赛人与税吏（路18:9-14）","https://ccifellowship.org/sermons/text/100"),("用属世的钱财结交属天的朋友（路16:9）","https://ccifellowship.org/sermons/text/102"),("海德堡要理问答第 48 主日：神国的到来","https://ccifellowship.org/sermons/heidelberg-catechism/lord-day-48"),("耶稣基督是唯一的救主（徒4:12，延伸）","https://ccifellowship.org/sermons/text/98")]),
       ("经文与地图",[("和合本修订版（RCUV 2010）经文：信望爱站 FHL 圣经 API（version=rcuv）","https://bible.fhl.net/json/"),("Natural Earth 地图数据（公有领域）","https://www.naturalearthdata.com/"),("Leaflet 1.9.4（本站本地打包）","https://leafletjs.com/"),("DARE 罗马帝国数字地图","https://dh.gu.se/dare/"),("OpenStreetMap","https://www.openstreetmap.org/copyright"),("Esri 底图","https://www.esri.com/")]),
       ("改革宗参考（未直接引用原文，仅供延伸）",[("ccreformed.org","https://www.ccreformed.org/"),("reformedbeginner.net","https://www.reformedbeginner.net/"),("加拿大改革宗教会 CanRC","https://canrc.org/"),("北美联合改革宗教会 URCNA","https://www.urcna.org/"),("传承改革宗教会 HRC","https://heritagereformed.com/"),("基督教改革宗教会 PRCA","https://prca.org/"),("正统长老会 OPC","https://opc.org/"),("加拿大改革宗神学院 Canadian Reformed Theological Seminary","https://canadianreformedseminary.ca/"),("CRTS（crts.edu）","https://crts.edu/"),("威斯敏斯特神学院 WTS","https://www.wts.edu/")]),
       ("威斯敏斯特标准（比较用）",[("RTF-USA 简体中文译本（贾少彬 译），本站引文取自其数据","https://rtf-usa.org/")])]
    b=['<h2 id="s1">🔖 来源</h2>']
    for k,(t,L) in enumerate(S): b.append(f'<h3 id="s1-{k}">{t}</h3><ul class="src">'+"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n,u in L)+'</ul>')
    b.append('<h2 id="s2">✅ 校验结果（构建时自动生成）</h2><div class="tbl"><table><tbody>'+"".join(f'<tr><td><b>{k}</b></td><td>{v}</td></tr>' for k,v in stats)+'</tbody></table></div>')
    b.append('<h2 id="s3">⚠️ 说明与局限</h2><ul class="src"><li>信条与讲道引文逐字取自 ccifellowship.org 的中文译本；其他译本措辞可能不同。</li><li>作者、年代、写作地点（如马太写于巴勒斯坦或安提阿）列出改革宗与保守福音派常见观点，学界有其他看法。</li><li>地图路线为依据福音书地名连成的示意线，不代表精确的古代道路；以马忤斯、格拉森等地点位置有不同说法；耶路撒冷图为非比例示意。</li><li>独有材料比例为常被引用的近似统计。</li><li>讲解、口诀与图表为本站学习整理，不是任何教会的正式文件；权威在圣经，其次在教会公认的信条。</li></ul>')
    b.append(f'<h2 id="s4">🗂️ 版本</h2><div class="tbl"><table><thead><tr><th>版本</th><th>日期</th><th>说明</th></tr></thead><tbody><tr><td><b>{VER}</b></td><td>{DATE}</td><td>修复历史页「日期满足」阶段卡片黑色竖排文字重叠（标签误用序号徽章样式）；全站深浅主题重叠与对比度排查：浅色主题金色徽章深底深字、图标记忆地图编号与关键词谱编号偏淡、实时地图占位文字、历史页时间线年份压住圆点；新增历史页可拖动年代轴（主前 539–主后 95，拖动滑块 / 点按节点 / 前后按钮 / 键盘，经文可弹出）；记忆宫殿括号经文不再拆行；新增「回到本页目录」浮动按钮；质检加入文字重叠、溢出与对比度自动检查。</td></tr><tr><td>v2.6.0</td><td>2026-12-26（北京时间）</td><td>参考 whole-bible-study-continental-GROKstudy 深度重构导航与排版：顶栏升级为六组编号下拉导航（①–⑥，1.1–6.2），左侧目录升级为三级同步编号（一、/ 1. / 1.1）并配备「展开到 1级/2级/3级/全部」快捷栏与拖动调宽；首页直入「四福音书」实质核心研读，原阅读导览后置为独立页（6.1 阅读导览）；新增「3.2 核心专题」页（登山宝训与主祷文、弥赛亚预言应验总谱、橄榄山讲论末世观）；全站清理正文冗余括号与元提示，修复教义页原始经文标记，优化段落间距与深浅双主题对比度。</td></tr><tr><td>v2.5.0</td><td>2026-12-25（北京时间）</td><td>修复历史页「日期满足」文字重叠，全站深浅双主题对比度排查与修复，新增主前 539–主后 95 年可拖动互动年代轴与回到本页目录浮动按钮，滚动流畅度复测与六宽度 84 项全绿质检。</td></tr><tr><td>v2.4.0</td><td>2026-12-25</td><td>桌面顶栏自适应 +「更多 ▾」下拉与全站搜索；全站表格手机卡片化无截断；修复 history 页原始 Markdown 链接；浅色主题对比度 ≥4.5:1 与触控热区扩大；手机版信经文氏图/全章地理节奏网格/讲解图全屏放大；说明与图例移至页底；新增四卷全 89 章逐章导读、20 道罪-救赎-感恩讨论题与四维应用、跨卷比喻/神迹总表、约翰六大讲论、第二圣殿史料来源、人物群像、马可结尾说明、四大教义核心概念（CCI 逐字）、来源页记忆地图与记忆错题本。</td></tr><tr><td>v2.3.0</td><td>2026-11-29</td><td>13 页新增图标记忆地图：一屏图块 / 完整标题 / 结构 / 圣约脉络 / 关键词谱五种模式 + 串讲动画；图块出处点开和合本修订版。</td></tr><tr><td>v2.2.0</td><td>2026-11-29</td><td>全站经文出处可点开和合本修订版（RCUV 2010，信望爱 FHL 授权 API 取得、离线打包，缺节 0）；新增视频·动画页、文化区域图、农事年历、四种语言、日期满足、约翰的逾越节、时辰与守夜、以色列→基督→教会、七处争议经文、19 处必背钥节；顺滑度优化（触屏背景静止、滚动中暂停装饰动画、跨页 View Transition 与预取）；引文核对加入和合本修订版全文。</td></tr><tr><td>v2.1.1</td><td>2026-11-14（台北时间）</td><td>三级可折叠目录（h2/h3/h4 → 一/二/三级，一级编号，拖动调宽并记忆）；每页「30 秒抓核心」；四卷「地理节奏条」；新增节期轮、步行距离图、权力金字塔；底图换为 17 个实测可用来源（剔除需密钥/占位图来源）并加入并行测速与自动选源；装饰动画屏幕外与滚动中暂停、CSS 滚动进度条、触屏顶栏去模糊；章节结构重整；地图初始化拆成短任务并等滚动停下再执行、页面空闲时预载地图引擎；目录 / 页内锚点 / 带 # 打开页面均精确落点；首页、对观、记忆页补齐二级目录；多宽度交互质检含目录拖动与逐级展开、断网回退测试。</td></tr><tr><td>v2.0.0</td><td>2026-11-14（台北时间）</td><td>新增「地图·历史·文化」页与 11 张地图模块（离线讲解图 + 本地 Leaflet 实时地图，11 种底图自动回退）；每卷「本质核心」；8 种统一标记与图例、标记开关；性能重构（去除大面积毛玻璃与模糊动画、滚动监听改为 IntersectionObserver、content-visibility、桌面顺滑滚动）；信经朗读；多宽度交互质检。</td></tr><tr><td>v1.0.0</td><td>2026-10-31（台北时间）</td><td>首次发布：四福音书逐卷深读、整本圣经与圣约、时间线与巴勒斯坦地图、对观与受难周、教义主题、三大信经背诵与比较、记忆自测。</td></tr></tbody></table></div>')
    return "".join(b)
