# 滚动渲染开销：390px 手机 + 6× CPU 降速，各页滚动 6 秒，记录 CDP 渲染指标增量（布局 / 样式重算 / 脚本 / 任务总时长）与 >33ms 帧。
# 用法：python3 tools/perf2.py <label> [docs_dir]
import asyncio, json, os, sys, subprocess, time
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABEL=sys.argv[1] if len(sys.argv)>1 else "run"; D=sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,"docs")
PORT=int(os.environ.get("PORT","8961")); PAGES=os.environ.get("PAGES","index,matthew,john,maps,history,synoptic,doctrine,memory").split(",")
INJ="""window.__ft=[];(function(){let l=performance.now();function f(t){__ft.push(t-l);l=t;requestAnimationFrame(f)}requestAnimationFrame(f)})();"""
K=["LayoutCount","RecalcStyleCount","LayoutDuration","RecalcStyleDuration","ScriptDuration","TaskDuration"]
async def run(br,f):
    ctx=await br.new_context(viewport={"width":390,"height":844},device_scale_factor=3,is_mobile=True,has_touch=True)
    pg=await ctx.new_page(); cdp=await ctx.new_cdp_session(pg); await cdp.send("Performance.enable")
    await cdp.send("Emulation.setCPUThrottlingRate",{"rate":6})
    await pg.goto(f"http://127.0.0.1:{PORT}/{f}.html",wait_until="load"); await pg.wait_for_timeout(2500)
    await pg.evaluate(INJ); await pg.wait_for_timeout(200); await pg.evaluate("__ft.length=0")
    m0={x["name"]:x["value"] for x in (await cdp.send("Performance.getMetrics"))["metrics"]}
    t0=time.time()
    while time.time()-t0<6:
        await pg.evaluate("window.scrollBy(0,120)"); await pg.wait_for_timeout(16)
    await pg.wait_for_timeout(400)
    m1={x["name"]:x["value"] for x in (await cdp.send("Performance.getMetrics"))["metrics"]}
    ft=await pg.evaluate("__ft"); await ctx.close()
    r={k:round((m1[k]-m0[k])*(1000 if "Duration" in k else 1)) for k in K}
    r["frames"]=len(ft); r["slow_gt33"]=sum(1 for x in ft if x>33); r["p95_ms"]=round(sorted(ft)[int(len(ft)*.95)],1) if ft else 0
    return r
async def main():
    srv=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"-d",D,"--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    res={}
    try:
        async with async_playwright() as p:
            br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
            for f in PAGES: res[f]=await run(br,f); print(f,res[f],flush=True)
            await br.close()
    finally: srv.kill()
    tot={k:sum(v[k] for v in res.values()) for k in list(res[PAGES[0]].keys()) if k!="p95_ms"}
    res["_total"]=tot; print("TOTAL",tot)
    os.makedirs(os.path.join(ROOT,"build","perfsum"),exist_ok=True)
    json.dump(res,open(os.path.join(ROOT,"build","perfsum",f"perf2_{LABEL}.json"),"w"),ensure_ascii=False,indent=1)
asyncio.run(main())
