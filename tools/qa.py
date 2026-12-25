# v2 Playwright QA：5 种宽度 × 14 页；逐一点击/展开全部交互元素，检查横向溢出、裁切、顶栏重叠、弹层越界、JS 错误、地图载入与底图切换
import asyncio, json, os, sys, subprocess, time, socket
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=os.path.join(ROOT,"docs"); OUT=os.path.join(ROOT,"build","qa"); os.makedirs(OUT,exist_ok=True)
PAGES=[f for f in sorted(os.listdir(D)) if f.endswith(".html") and (not os.environ.get("ONLY") or f[:-5] in os.environ["ONLY"].split(","))]
WIDTHS=[int(x) for x in os.environ.get("WIDTHS","360,390,768,1024,1440").split(",")]
CHECK=r"""()=>{const de=document.documentElement,vw=de.clientWidth,res={sw:de.scrollWidth,vw:vw,off:[],clip:[],hdr:[]};
const scrollers=n=>{for(let p=n.parentElement;p;p=p.parentElement){const s=getComputedStyle(p);if(/(auto|scroll|hidden|clip)/.test(s.overflowX)&&p!==document.body&&p!==de)return true;if(p.id==='toc'||p.id==='navdrop')return true}return false};
document.querySelectorAll('main *').forEach(n=>{if(n.closest('.leaflet-container,svg'))return;const r=n.getBoundingClientRect();if(!r.width||getComputedStyle(n).position==='fixed')return;
 if((r.right>vw+1||r.left<-1)&&!scrollers(n))res.off.push((n.className||n.tagName)+' '+Math.round(r.left)+'→'+Math.round(r.right));
 const s=getComputedStyle(n);if(['P','LI','TD','B','SPAN','A','H2','H3','H4','SMALL','BUTTON'].includes(n.tagName)&&s.overflowX==='visible'&&n.scrollWidth>n.clientWidth+2&&n.clientWidth>0&&s.display!=='inline'&&!scrollers(n))res.clip.push(n.tagName+'.'+n.className+':'+n.textContent.slice(0,20))});
const hs=[...document.querySelectorAll('.top > *')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.getBoundingClientRect());
for(let i=0;i<hs.length;i++)for(let j=i+1;j<hs.length;j++){const a=hs[i],b=hs[j];if(a.right>b.left+1&&b.right>a.left+1&&a.bottom>b.top&&b.bottom>a.top)res.hdr.push(i+'x'+j)}
res.off=res.off.slice(0,6);res.clip=res.clip.slice(0,6);return res}"""
VISUAL="async () => {\n  const out={overlap:[],spill:[],contrast:[],tlyr:[]};\n  const sleep=ms=>new Promise(r=>setTimeout(r,ms));\n  document.querySelectorAll('details').forEach(d=>d.open=true);\n  document.querySelectorAll('.reveal').forEach(d=>{d.classList.add('in');d.style.transition='none'});\n  // 入场动画（fpop 等）在屏幕外被暂停在 opacity:0，滚到时才播放；先结束全部动画，按最终状态测量，避免把动画中间帧当成低对比度\n  document.getAnimations().forEach(a=>{try{ if(a.effect && a.effect.getComputedTiming().iterations===Infinity) a.pause(); else a.finish(); }catch(e){}});\n  const skip=e=>e.closest('svg,.leaflet-container,#toc,.top,.vpop,#searchmodal,#navdrop,script,style,noscript,[aria-hidden=true],.sr-only,.skip,.fab,.sa-s:not(.on)');\n  const hiddenFace=e=>{const fl=e.closest('.flip'); if(!fl) return false; const on=fl.classList.contains('on'); if(e.closest('.fb')&&!on) return true; if(e.closest('.ff')&&on) return true; return false};\n  const scan=()=>{\n    const items=[];\n    const walker=document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT);\n    let n; while(n=walker.nextNode()){\n      const t=n.textContent.trim(); if(!t) continue;\n      const p=n.parentElement; if(!p||skip(p)||hiddenFace(p)) continue;\n      if(!p.checkVisibility({checkOpacity:true,checkVisibilityCSS:true,contentVisibilityAuto:true})) continue;\n      const rg=document.createRange(); rg.selectNodeContents(n);\n      for(const r of rg.getClientRects()){ if(r.width<1||r.height<1) continue; if(r.bottom<0||r.top>innerHeight) continue; items.push({t,p,r}); }\n    }\n    // 1) text spilling outside its own small box (e.g. a label squeezed into a fixed-size badge)\n    for(const p of new Set(items.map(i=>i.p))){\n      const s=getComputedStyle(p); if(s.display==='inline'||p.children.length) continue;\n      if(s.overflowX!=='visible'||s.overflowY!=='visible') continue;\n      const pr=p.getBoundingClientRect(); if(pr.width>120||pr.height>80) continue;\n      const rg=document.createRange(); rg.selectNodeContents(p); const rs=[...rg.getClientRects()]; if(!rs.length) continue;\n      const top=Math.min(...rs.map(r=>r.top)), bot=Math.max(...rs.map(r=>r.bottom)), lf=Math.min(...rs.map(r=>r.left)), rt=Math.max(...rs.map(r=>r.right));\n      if(bot>pr.bottom+3||top<pr.top-3||rt>pr.right+3||lf<pr.left-3) out.spill.push(p.tagName+'.'+p.className+' \"'+p.textContent.trim().slice(0,12)+'\"');\n      // vertical stacking inside a narrow box\n      const cjk=(p.textContent.match(/[\\u4e00-\\u9fff]/g)||[]).length;\n      if(cjk>=2 && rs.length>=2 && pr.width<28) out.spill.push('vertical '+p.tagName+'.'+p.className+' \"'+p.textContent.trim().slice(0,12)+'\"');\n    }\n    // 2) overlap between text of unrelated elements\n    items.sort((a,b)=>a.r.top-b.r.top);\n    for(let i=0;i<items.length;i++){\n      const a=items[i];\n      for(let j=i+1;j<items.length;j++){\n        const b=items[j]; if(b.r.top > a.r.bottom) break;\n        if(a.p===b.p || a.p.contains(b.p) || b.p.contains(a.p)) continue;\n        const ox=Math.min(a.r.right,b.r.right)-Math.max(a.r.left,b.r.left);\n        const oy=Math.min(a.r.bottom,b.r.bottom)-Math.max(a.r.top,b.r.top);\n        if(ox>3 && oy>3 && ox*oy > 0.25*Math.min(a.r.width*a.r.height,b.r.width*b.r.height))\n          out.overlap.push(a.p.tagName+'.'+a.p.className+' \"'+a.t.slice(0,10)+'\" <> '+b.p.tagName+'.'+b.p.className+' \"'+b.t.slice(0,10)+'\"');\n      }\n    }\n    // 3) timeline year labels colliding with the dot (pseudo-element)\n    document.querySelectorAll('.tli').forEach(li=>{\n      const y=li.querySelector('.yr'); if(!y||!y.firstChild) return;\n      const yr=y.getBoundingClientRect(); if(yr.bottom<0||yr.top>innerHeight) return;\n      const rg=document.createRange(); rg.selectNodeContents(y); const tr=rg.getBoundingClientRect();\n      const ps=getComputedStyle(li,'::before'); const dl=li.getBoundingClientRect().left+parseFloat(ps.left);\n      if(tr.right>dl-2) out.tlyr.push('year \"'+y.textContent.trim()+'\" overlaps dot');\n    });\n    // 4) contrast against nearest painted background (solid colour or gradient stops)\n    const parse=c=>{if(!c)return null;let m=c.match(/rgba?\\(([^)]+)\\)/);if(m){const v=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number);return {r:v[0],g:v[1],b:v[2],a:v.length>3?v[3]:1}};m=c.match(/color\\(srgb ([^)]+)\\)/);if(m){const v=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number);return {r:v[0]*255,g:v[1]*255,b:v[2]*255,a:v.length>3?v[3]:1}};return null};\n    const lum=c=>{const f=x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b)};\n    const over=(fg,bg)=>({r:fg.r*fg.a+bg.r*(1-fg.a),g:fg.g*fg.a+bg.g*(1-fg.a),b:fg.b*fg.a+bg.b*(1-fg.a),a:1});\n    const bgOf=e=>{\n      let layers=[];\n      for(let p=e;p;p=p.parentElement){\n        const s=getComputedStyle(p); const c=parse(s.backgroundColor);\n        const img=s.backgroundImage||'none';\n        if(/gradient/.test(img)){\n          const cols=[]; const re=/rgba?\\([^)]+\\)|color\\(srgb [^)]+\\)/g; let m; while(m=re.exec(img)){const q=parse(m[0]); if(q) cols.push(q)}\n          if(cols.length){ // gradient painted above this element's background colour\n            let base=c&&c.a>0?c:null; layers.push({grad:cols,base});\n            if(!base||base.a>=0.99) { if(base&&base.a>=0.99) break; }\n            continue;\n          }\n        }\n        if(c&&c.a>0){layers.push({solid:c}); if(c.a>=0.99) break;}\n      }\n      let base=parse(getComputedStyle(document.body).backgroundColor); if(!base||base.a<1) base={r:255,g:255,b:255,a:1};\n      // composite bottom-up\n      let cands=[base];\n      for(let i=layers.length-1;i>=0;i--){\n        const L=layers[i];\n        if(L.solid) cands=cands.map(u=>over(L.solid,u));\n        else { const nc=[]; for(const u of cands){ const b2=L.base?over(L.base,u):u; for(const g of L.grad) nc.push(over(g,b2)); } cands=nc.slice(0,32); }\n      }\n      return cands;\n    };\n    const done=new Set();\n    for(const it of items){\n      const p=it.p; if(done.has(p))continue; done.add(p);\n      if(!/[\\p{L}\\p{N}]/u.test(it.t)) continue;\n      const s=getComputedStyle(p); const fg0=parse(s.webkitTextFillColor||s.color); if(!fg0) continue;\n      if(s.webkitTextFillColor==='rgba(0, 0, 0, 0)'||s.backgroundClip==='text'||s.webkitBackgroundClip==='text') continue;\n      let op=1; for(let q=p;q;q=q.parentElement){op*=parseFloat(getComputedStyle(q).opacity)}\n      let worst=99;\n      for(const bg of bgOf(p)){ let fg=over(fg0,bg); if(op<1) fg=over({...fg,a:op},bg); const L1=lum(fg),L2=lum(bg); const cr=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05); if(cr<worst) worst=cr; }\n      const fs=parseFloat(s.fontSize), bold=parseInt(s.fontWeight)>=700;\n      const min=(fs>=24||(fs>=18.66&&bold))?3:4.5;\n      if(worst<min-0.05) out.contrast.push(p.tagName+'.'+p.className+' \"'+it.t.slice(0,14)+'\" '+worst.toFixed(2));\n    }\n  };\n  const H0=document.documentElement.scrollHeight; let y=0;\n  while(true){ window.scrollTo(0,y); await sleep(90); scan(); const H=document.documentElement.scrollHeight; if(y+innerHeight>=H) break; y+=Math.round(innerHeight*0.8); }\n  window.scrollTo(0,0);\n  for(const k in out) out[k]=[...new Set(out[k])];\n  return out;\n}"
async def safe_click(pg, loc, log, name):
    try:
        await loc.scroll_into_view_if_needed(timeout=3000); await loc.click(timeout=3000); return True
    except Exception as e:
        log.append(f"click-fail {name}: {str(e)[:80]}"); return False
async def run_page(pg, url, f, w, errs):
    log=[]; stats={}
    await pg.goto(url, wait_until="load"); await pg.wait_for_timeout(300)
    assert "四福音书" in await pg.title(), f
    # 1 TOC open/close
    TV="(()=>{const r=document.querySelector('#toc').getBoundingClientRect();return r.right>50&&r.left>=-1})()"
    v0=await pg.evaluate(TV)
    await safe_click(pg, pg.locator("#tocbtn"), log, "tocbtn"); await pg.wait_for_timeout(450)
    v1=await pg.evaluate(TV)
    if v1==v0: log.append(f"toc toggle had no effect ({v0})")
    if w<=1100 and v1:
        try: await pg.locator("#scrim").click(position={"x":w-12,"y":400},timeout=3000)
        except Exception as e: log.append("scrim click fail "+str(e)[:60])
    elif w>1100 and not v1: await safe_click(pg, pg.locator("#tocbtn"), log, "tocbtn2")
    await pg.wait_for_timeout(900)
    if w>1100 and not await pg.evaluate(TV): log.append("toc not restored")
    if w<=1100 and await pg.evaluate(TV): log.append("mobile toc not closed")
    # 1b TOC 三级折叠 + 拖动调宽（v2.1.0）
    if w<=1100: await safe_click(pg, pg.locator("#tocbtn"), log, "tocbtn-open"); await pg.wait_for_timeout(450)
    for tx in ["all","l1","l2","all"]:
        await safe_click(pg, pg.locator(f'#toc [data-tx="{tx}"]'), log, "toc-"+tx); await pg.wait_for_timeout(80)
        if tx=="l1" and await pg.evaluate("[...document.querySelectorAll('#toc li.l2')].some(e=>e.offsetParent)"): log.append("toc l1-only still shows l2")
        if tx=="all" and await pg.evaluate("[...document.querySelectorAll('#toc li.l3,#toc li.l2')].some(e=>!e.offsetParent)"): log.append("toc expand-all hides items")
    tg=pg.locator("#toc .tg"); ntg=await tg.count(); stats["toc_tg"]=ntg; stats["toc_lv"]=await pg.evaluate("[1,2,3].map(l=>document.querySelectorAll('#toc li.l'+l).length)")
    for k in range(ntg):
        if await tg.nth(k).is_visible(): await tg.nth(k).click(timeout=2000); await tg.nth(k).click(timeout=2000)
    async def toc_ok(tag):
        r=await pg.evaluate("""(()=>{const t=document.querySelector('#toc'),tr=t.getBoundingClientRect();const bad=[...t.querySelectorAll('a,button,input')].filter(e=>e.offsetParent).filter(e=>{const r=e.getBoundingClientRect();return r.right>tr.right+1||r.left<tr.left-1}).length;return {sw:t.scrollWidth,cw:t.clientWidth,bad,vw:innerWidth,right:tr.right}})()""")
        if r["sw"]>r["cw"]+1 or r["bad"] or r["right"]>r["vw"]+1: log.append(f"toc overflow {tag} {r}")
    await toc_ok("expanded")
    rs=pg.locator("#tocrs")
    if await rs.is_visible():
        bb=await rs.bounding_box(); x0=bb["x"]+bb["width"]/2; y0=bb["y"]+min(300,bb["height"]/2)
        w0=await pg.evaluate("document.querySelector('#toc').getBoundingClientRect().width")
        await pg.mouse.move(x0,y0); await pg.mouse.down(); await pg.mouse.move(x0+160,y0,steps=6); await pg.mouse.up(); await pg.wait_for_timeout(250)
        w1=await pg.evaluate("document.querySelector('#toc').getBoundingClientRect().width")
        if w1<=w0+20 and w0<min(720,w*0.6)-30: log.append(f"toc drag-wider failed {w0}->{w1}")
        await toc_ok("wide")
        if w>1100:
            ml=await pg.evaluate("document.querySelector('main').getBoundingClientRect().left")
            if abs(ml-w1)>2: log.append(f"main not following toc width {ml} vs {w1}")
        bb=await rs.bounding_box(); await pg.mouse.move(bb["x"]+bb["width"]/2,y0); await pg.mouse.down(); await pg.mouse.move(40,y0,steps=6); await pg.mouse.up(); await pg.wait_for_timeout(250)
        w2=await pg.evaluate("document.querySelector('#toc').getBoundingClientRect().width")
        if w2<219: log.append(f"toc min clamp failed {w2}")
        await toc_ok("narrow"); stats["toc_drag"]=[round(w0),round(w1),round(w2)]
        if await pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth"): log.append("page overflow after toc drag")
        await rs.dblclick(); await pg.wait_for_timeout(200)
    if w<=1100:
        await safe_click(pg, pg.locator("#tocx"), log, "tocx"); await pg.wait_for_timeout(450)
        if await pg.evaluate(TV): log.append("toc not closed by tocx")
    # 2 nav dropdown (mobile)
    if await pg.locator("#navbtn").is_visible():
        await safe_click(pg, pg.locator("#navbtn"), log, "navbtn"); await pg.wait_for_timeout(200)
        r=await pg.evaluate("(()=>{const r=document.querySelector('#navdrop').getBoundingClientRect();return [r.left,r.right,innerWidth]})()")
        if r[0]<-1 or r[1]>r[2]+1: log.append(f"navdrop overflow {r}")
        await pg.keyboard.press("Escape")
    # 3 legend + marks + theme
    await safe_click(pg, pg.locator("#legend summary"), log, "legend")
    await safe_click(pg, pg.locator("#markbtn"), log, "markbtn"); nm=await pg.evaluate("document.documentElement.classList.contains('nomark')")
    if not nm: log.append("marks toggle failed")
    await safe_click(pg, pg.locator("#markbtn2"), log, "markbtn2")
    await safe_click(pg, pg.locator("#themebtn"), log, "theme"); await safe_click(pg, pg.locator("#themebtn"), log, "theme2")
    # 4 经文弹窗（和合本修订版）：每页抽样 6 处；打开→内容→越界→再点同一处关闭；点外部关闭；Esc 关闭；手机为底部抽屉
    stats["vr"]=await pg.locator("main .vr[data-r]").count(); vs=pg.locator("main .vr[data-r]:not(.fb .vr):not(.sa .vr):not(.imap .vr):visible"); n=await vs.count(); stats["vr_ok"]=0
    PS="(()=>{const p=document.querySelector('#vpop');if(!p||p.hidden)return null;const r=p.getBoundingClientRect();return {l:r.left,r:r.right,t:r.top,b:r.bottom,vw:document.documentElement.clientWidth,vh:innerHeight,sheet:p.classList.contains('sheet'),txt:p.querySelector('.vpbd').textContent}})()"
    picks=sorted(set([0,n-1]+[k*n//6 for k in range(6)])) if n else []
    for k,i in enumerate(picks):
        el=vs.nth(i)
        if not await safe_click(pg, el, log, "vr"): continue
        try: await pg.wait_for_function("(()=>{const p=document.querySelector('#vpop');return p&&!p.hidden&&!/载入经文/.test(p.textContent)})()",timeout=4000)
        except Exception: log.append("popover not loaded "+(await el.get_attribute("data-r") or "")); continue
        await pg.wait_for_timeout(450)
        r=await pg.evaluate(PS)
        if not r: log.append("popover missing"); continue
        if r["l"]<-1 or r["r"]>r["vw"]+1 or r["b"]>r["vh"]+1 or r["t"]<0: log.append(f"popover overflow {r['l']:.0f},{r['r']:.0f},{r['t']:.0f},{r['b']:.0f}")
        if (w<600)!=r["sheet"]: log.append("sheet mode wrong")
        if "未收录" in r["txt"] or len(r["txt"].strip())<4: log.append("popover empty "+(await el.get_attribute("data-r") or ""))
        else: stats["vr_ok"]+=1
        m=k%3
        if m==0:
            try: await el.click(timeout=3000)
            except Exception as ex: log.append("re-click blocked "+str(ex)[:60])
            await pg.wait_for_timeout(120)
            if await pg.evaluate(PS): log.append("re-click did not close")
        elif m==1:
            await pg.keyboard.press("Escape"); await pg.wait_for_timeout(80)
            if await pg.evaluate(PS): log.append("Esc did not close")
        else:
            await pg.evaluate("(()=>{const r=document.querySelector('#vpop').getBoundingClientRect(),vw=innerWidth;for(const y of [140,200,260,320]){const e=document.elementFromPoint(vw-6,y)||document.elementFromPoint(6,y);if(e&&e.closest('main')&&!e.closest('.vr,a,button,#vpop,summary,.hot')&&(y<r.top||y>r.bottom)){e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));return}}document.querySelector('main').click()})()"); await pg.wait_for_timeout(120)
            if await pg.evaluate(PS): log.append("outside click did not close")
    if n:  # 键盘：Enter 打开，Esc 关闭
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(100)
        await vs.first.focus(); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
        if not await pg.evaluate(PS): log.append("keyboard Enter did not open: "+str(await pg.evaluate("[document.activeElement.className,document.activeElement.dataset.r,window.__verse&&!!window.__verse.cur]")))
        await pg.keyboard.press("Escape")
    # 5 expand all details, flip all cards
    stats["details"]=await pg.evaluate("(()=>{const d=[...document.querySelectorAll('main details')];d.forEach(x=>x.open=true);return d.length})()")
    fl=pg.locator(".flip"); nf=await fl.count(); stats["flip"]=nf
    for i in range(nf):
        await safe_click(pg, fl.nth(i), log, "flip")
    # 6 timeline filters
    tb=pg.locator(".tlf button"); 
    for i in range(await tb.count()): await safe_click(pg, tb.nth(i), log, "tlf")
    if await tb.count(): await safe_click(pg, tb.nth(0), log, "tlf0")
    # 7 recite modes
    rb=pg.locator(".rmodes button:not(.tts)"); stats["rmodes"]=await rb.count()
    for i in range(await rb.count()): await safe_click(pg, rb.nth(i), log, "rmode")
    for i in range(await rb.count()):
        t=await rb.nth(i).get_attribute("data-m")
        if t=="read" or t=="big": await safe_click(pg, rb.nth(i), log, "rmode-reset")
    # 8 memory page
    for sel in ["#fcshuf","#fcall","#czre",".cz2 .btn","#qzo button","#qznext","#qzre","#plan input"]:
        loc=pg.locator(sel)
        if await loc.count(): await safe_click(pg, loc.first, log, sel)
    # 8b v2.2.0 新模块：故事动画、经文卡全开/全合、视频点击插入播放器（拦截外网）
    for sel in [".sa-next",".sa-next",".sa-prev",".sa-play",".sa-play",".sa-dot","#kvall","#kvnone","#kvall",".kvc"]:
        loc=pg.locator(sel)
        if await loc.count(): await safe_click(pg, loc.first, log, sel)
    if await pg.locator(".sa").count():
        if await pg.locator(".sa-s.on").count()!=await pg.locator(".sa").count(): log.append("story anim no active scene")
        if await safe_click(pg, pg.locator(".sa-s.on .vr").first, log, "sa-vr"):
            await pg.wait_for_timeout(300)
            if not await pg.evaluate("(()=>{const p=document.querySelector('#vpop');return p&&!p.hidden})()"): log.append("story ref popover did not open")
            await pg.keyboard.press("Escape")
    vb=pg.locator(".vid-play"); stats["vids"]=await vb.count()
    if stats["vids"]:
        await pg.route("**/*youtube*/**", lambda r: r.fulfill(status=200, body="<html></html>", content_type="text/html"))
        await safe_click(pg, vb.first, log, "vid"); await pg.wait_for_timeout(200)
        if not await pg.locator(".vid.on iframe").count(): log.append("video iframe not inserted")
    # 8c v2.3.0 图标记忆地图：五种模式逐个切换两轮；一屏图块逐个点开再点收起；其他模式抽样；检查图块文字不被截断、不越界；串讲开始/停止
    im=pg.locator(".imap")
    if await im.count():
        stats["im_tiles"]=0; stats["im_clicks"]=0
        await im.scroll_into_view_if_needed()
        tabs=im.locator(".im-tab"); nt=await tabs.count(); stats["im_tabs"]=nt
        TRUNC="""m=>{const vw=document.documentElement.clientWidth,mr=m.getBoundingClientRect(),bad=[];const p=m.querySelector('.im-pane:not([hidden])');
          p.querySelectorAll('.im-t,.im-kw').forEach(t=>{const r=t.getBoundingClientRect();if(r.right>mr.right+1||r.left<mr.left-1||r.right>vw)bad.push('out:'+t.textContent.slice(0,8));
            t.querySelectorAll('small,span,b,em').forEach(x=>{if(x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).display!=='inline')bad.push('trunc:'+x.textContent.slice(0,8))});
            if(t.scrollHeight>t.clientHeight+2||t.scrollWidth>t.clientWidth+2)bad.push('clip:'+t.textContent.slice(0,8))});
          const ts=[...p.querySelectorAll('.im-t,.im-kw')].map(t=>t.getBoundingClientRect());
          for(let i=0;i<ts.length;i++)for(let j=i+1;j<Math.min(ts.length,i+8);j++){const a=ts[i],b=ts[j];if(a.right>b.left+1&&b.right>a.left+1&&a.bottom>b.top+1&&b.bottom>a.top+1)bad.push('overlap '+i+'/'+j)}
          return {bad:bad.slice(0,5),n:ts.length,h:p.getBoundingClientRect().height}}"""
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(100)
        for rnd in range(2):
            for k in range(nt):
                await safe_click(pg, tabs.nth(k), log, "im-tab"); await pg.wait_for_timeout(420)
                name=await tabs.nth(k).get_attribute("data-pane")
                vis=await im.evaluate("(m,n)=>{const p=m.querySelector('.im-pane:not([hidden])');return p&&p.dataset.pane===n&&m.querySelectorAll('.im-pane:not([hidden])').length===1}", name)
                if not vis: log.append("imap pane not switched "+name)
                r=await im.evaluate(TRUNC)
                if r["bad"]: log.append(f"imap {name}: {r['bad']}")
                if rnd==0 and name=="fit": stats["im_tiles"]=r["n"]; stats["im_fit_h"]=round(r["h"])
                # 点图块
                tl=im.locator(".im-pane:not([hidden]) .im-t, .im-pane:not([hidden]) .im-kw"); n=await tl.count()
                idx=list(range(n)) if (name=="fit" and rnd==0) else sorted(set([0,n//2,n-1]))
                for i in idx:
                    t=tl.nth(i); href=await t.get_attribute("href"); isref=await t.get_attribute("data-r")
                    if href and not href.startswith("#"):
                        if not os.path.exists(os.path.join(D,href.split("#")[0])): log.append("imap bad link "+href)
                        continue
                    try: await t.scroll_into_view_if_needed(timeout=3000); await pg.wait_for_timeout(260 if w>1000 or not await pg.evaluate("matchMedia('(pointer:coarse)').matches") else 60)
                    except Exception: pass
                    if not await safe_click(pg, t, log, "im-tile"): continue
                    stats["im_clicks"]+=1
                    if isref:
                        await pg.wait_for_timeout(180)
                        if not await pg.evaluate("(()=>{const p=document.querySelector('#vpop');return p&&!p.hidden})()"): log.append("imap tile popover not open "+isref+" "+str(await pg.evaluate("(()=>{const c=window.__verse&&__verse.cur;const p=document.querySelector('#vpop');return [c?c.className+'|'+c.dataset.r+'|'+(c===arguments[0]):null,p&&p.hidden,document.activeElement&&document.activeElement.className, scrollY]})()")))
                        try: await t.click(timeout=2500)
                        except Exception: await pg.keyboard.press("Escape")
                        await pg.wait_for_timeout(120)
                        if await pg.evaluate("(()=>{const p=document.querySelector('#vpop');return p&&!p.hidden})()"): log.append("imap tile re-click did not close "+isref); await pg.keyboard.press("Escape")
                    else:
                        await pg.wait_for_timeout(1500)
                        if href and await pg.evaluate("h=>!document.querySelector(h)",href): log.append("imap anchor missing "+href)
                        elif href and not await pg.evaluate("h=>{const r=document.querySelector(h).getBoundingClientRect();return r.top<innerHeight&&r.bottom>0}",href): log.append("imap anchor not scrolled into view "+href)
                        await im.scroll_into_view_if_needed()
        await pg.wait_for_timeout(1500); await im.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
        await safe_click(pg, tabs.nth(0), log, "im-tab0"); await pg.wait_for_timeout(300)
        pb=im.locator(".im-play"); await safe_click(pg, pb, log, "im-play"); await pg.wait_for_timeout(1700)
        if not await im.locator(".im-t.on, .im-kw.on").count(): log.append("imap play did not highlight")
        await safe_click(pg, pb, log, "im-stop")
        if await im.locator(".im-t.on, .im-kw.on").count(): log.append("imap play did not stop")
    # 9 map modules
    mods=pg.locator(".mapmod"); nm=await mods.count(); stats["maps"]=nm; stats["map_ok"]=0
    for i in range(nm):
        m=mods.nth(i)
        hots=m.locator(".mm-concept .hot")
        nh=await hots.count()
        for k in list(range(min(3,nh)))+([nh-1] if nh>3 else []):
            try: await hots.nth(k).click(timeout=2500)
            except Exception:
                # nested zones (e.g. temple courts): the outer zone's centre is covered by the inner one; activate via keyboard instead
                await hots.nth(k).focus(); await pg.keyboard.press("Enter")
        info=await m.locator(".mm-info").text_content()
        if "📍" not in (info or "") and await hots.count(): log.append(f"hot info not updated map{i}")
        lbs=m.locator(".maptools .lb[data-l]")
        for k in range(await lbs.count()): await safe_click(pg, lbs.nth(k), log, "lb"); await safe_click(pg, lbs.nth(k), log, "lb2")
        if await m.locator(".maptools .lb.play").count(): await safe_click(pg, m.locator(".maptools .lb.play"), log, "play")
        vb=m.locator(".veilbtn")
        if await vb.count(): await safe_click(pg, vb, log, "veil")
        await m.locator(".mm-canvas").scroll_into_view_if_needed()
        try:
            await pg.wait_for_function("el=>el.querySelector('.leaflet-container')", arg=await m.element_handle(), timeout=8000)
            ok=True
        except Exception: ok=False; log.append(f"leaflet not initialised map{i}")
        if ok:
            try: await pg.wait_for_function("el=>/✅|已改用/.test(el.querySelector('.mm-status').textContent)", arg=await m.element_handle(), timeout=12000); stats["map_ok"]+=1
            except Exception: log.append(f"tiles not ok map{i}: "+(await m.locator('.mm-status').text_content() or ''))
            lb=m.locator(".mm-layers button"); nl=await lb.count(); stats.setdefault("layers",nl)
            if i==0:
                for k in range(nl): await safe_click(pg, lb.nth(k), log, "layer"); await pg.wait_for_timeout(250)
                await safe_click(pg, lb.nth(0), log, "layer0")
            else: await safe_click(pg, lb.nth(1), log, "layer1")
            for a in ["fit","play","drag","drag"]:
                b=m.locator(f'.mm-btn[data-a="{a}"]')
                if await b.count(): await safe_click(pg, b, log, a)
            fb=m.locator('.mm-btn[data-a="full"]')
            await safe_click(pg, fb, log, "full"); await pg.wait_for_timeout(300)
            r=await pg.evaluate("el=>{const r=el.querySelector('.mm-live').getBoundingClientRect();return [r.width,r.height,innerWidth,innerHeight]}", await m.element_handle())
            if abs(r[0]-r[2])>20: log.append(f"fullscreen size {r}")
            await safe_click(pg, fb, log, "full-off")
            # leaflet popups: click a marker
            mk=m.locator(".leaflet-marker-icon, path.leaflet-interactive").first
            try:
                await mk.click(timeout=2000, force=True); await pg.wait_for_timeout(200)
            except Exception: pass
    await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'));scrollTo(0,0)")
    await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'));scrollTo(0,0)")
    await pg.wait_for_timeout(300)
    r=await pg.evaluate(CHECK); r["log"]=log; r["stats"]=stats; r["errs"]=errs[:]; errs.clear()
    # v2.5.0：文字重叠 / 徽章文字溢出 / 时间线年份压圆点 / 低对比度（深浅两种主题）
    theme0=await pg.evaluate("document.documentElement.dataset.theme||'dark'")
    vis={}
    for th in ("dark","light"):
        await pg.evaluate("t=>{document.documentElement.dataset.theme=t}", th); await pg.wait_for_timeout(150)
        v=await pg.evaluate(VISUAL)
        for k in ("overlap","spill","tlyr"):
            if v[k]: vis[th+":"+k]=v[k][:6]
        low=[c for c in v["contrast"] if float(c.rsplit(" ",1)[1])<2.5 and "eyebrow" not in c and ".sub" not in c]
        if low: vis[th+":contrast<2.5"]=low[:6]
        stats["contrast_lt45_"+th]=len(v["contrast"])
    await pg.evaluate("t=>{document.documentElement.dataset.theme=t}", theme0)
    r["visual"]=vis
    return r
async def main():
    global srv
    so=socket.socket(); so.bind(("127.0.0.1",0)); PORT=so.getsockname()[1]; so.close()
    srv=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--bind","127.0.0.1","-d",D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    rep={}; bad=0
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for w in WIDTHS:
            mob=w<700
            for f in PAGES:
              for attempt in range(3):
                try:
                    if srv.poll() is not None:
                        srv=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--bind","127.0.0.1","-d",D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
                    if not b.is_connected(): b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
                    ctx=await b.new_context(viewport={"width":w,"height":800 if mob else 900},device_scale_factor=1,is_mobile=mob,has_touch=mob); pg=await ctx.new_page(); errs=[]
                    pg.on("pageerror",lambda e,errs=errs:errs.append(str(e)))
                    pg.on("console",lambda m,errs=errs: errs.append("console:"+m.text) if m.type=="error" and "tile" not in m.text.lower() and "Failed to load resource" not in m.text else None)
                    r=await run_page(pg,f"http://127.0.0.1:{PORT}/{f}",f,w,errs); break
                except Exception as ex:
                    print("RETRY",w,f,str(ex)[:120],flush=True)
                    try: await ctx.close()
                    except Exception: pass
                    try: await b.close()
                    except Exception: pass
              else:
                  rep[f"{w}/{f}"]={"fatal":True}; bad+=1; continue
              if True:
                ok = r["sw"]<=r["vw"] and not r["off"] and not r["clip"] and not r["hdr"] and not r["errs"] and not r["log"] and not r.get("visual")
                bad += (not ok); rep[f"{w}/{f}"]=r
                print(("OK " if ok else "BAD"),w,f,"sw",r["sw"],"vw",r["vw"],r["off"][:3],r["clip"][:3],r["hdr"],r.get("visual"),r["errs"][:2],r["log"][:4],r["stats"],flush=True)
                await pg.screenshot(path=os.path.join(OUT,f"{w}-{f[:-5]}.png"),full_page=False)
                await ctx.close()
        await b.close()
    srv.terminate(); json.dump(rep,open(os.path.join(OUT,"qa.json"),"w"),ensure_ascii=False,indent=1); print("BAD PAGES",bad)
asyncio.run(main())
