# 交替 A/B 对比（抵消共享机器负载噪声）：旧版与新版逐页轮流测量，各 ROUNDS 轮取中位数。
# 用法：python3 tools/perfab.py <旧版docs目录> [新版docs目录]
import asyncio, json, os, sys, subprocess, time, statistics
sys.argv=[sys.argv[0],"ab"]+sys.argv[1:]
import importlib.util
spec=importlib.util.spec_from_file_location("p2",os.path.join(os.path.dirname(__file__),"perf2.py"))
src=open(spec.origin).read().split("async def main")[0]; ns={"__file__":spec.origin}; exec(compile(src,"perf2","exec"),ns)
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=sys.argv[2]; B=sys.argv[3] if len(sys.argv)>3 else os.path.join(ROOT,"docs")
R=int(os.environ.get("ROUNDS","3")); PAGES=os.environ.get("PAGES","index,matthew,john,maps,history,synoptic").split(",")
async def main():
    sv=[subprocess.Popen([sys.executable,"-m","http.server",str(pt),"-d",d,"--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for pt,d in ((8971,A),(8972,B))]; time.sleep(1)
    out={"before":{},"after":{}}
    try:
        async with async_playwright() as p:
            br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
            for f in PAGES:
                for r in range(R):
                    for lab,pt in (("before",8971),("after",8972)) if r%2==0 else (("after",8972),("before",8971)):
                        ns["PORT"]=pt; out[lab].setdefault(f,[]).append(await ns["run"](br,f))
                print(f,flush=True)
            await br.close()
    finally:
        for s in sv: s.kill()
    K=["LayoutDuration","RecalcStyleDuration","ScriptDuration","TaskDuration","slow_gt33"]
    summ={lab:{f:{k:statistics.median(x[k] for x in v) for k in K} for f,v in d.items()} for lab,d in out.items()}
    for lab in summ: summ[lab]["_total"]={k:sum(summ[lab][f][k] for f in PAGES) for k in K}
    print(json.dumps({l:summ[l]["_total"] for l in summ},ensure_ascii=False))
    json.dump({"raw":out,"median":summ,"rounds":R,"pages":PAGES},open(os.path.join(ROOT,"build","perfsum","perfab.json"),"w"),ensure_ascii=False,indent=1)
asyncio.run(main())
