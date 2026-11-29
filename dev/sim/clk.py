from playwright.sync_api import sync_playwright
import time,subprocess,sys,json
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','-d','/home/claude/game'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
SHIFT="(()=>{ const o=Date.now.bind(Date), OD=Date; window.__shift=%d; Date.now=()=>o()+window.__shift; window.Date=class extends OD{ constructor(...a){ if(a.length) super(...a); else super(o()+window.__shift); } }; window.Date.now=()=>o()+window.__shift; })();"
HIDE="localStorage.setItem('dq_guest','1');document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#dqload{display:none!important}#tut{display:none!important}';document.head.appendChild(s)});"
Q="()=>({now:Date.now(), day:dayKey(), wait:CLK.wait(), ok:CLK.ok, off:sessionStorage.getItem('dq_clk_off'), rl:sessionStorage.getItem('dq_clk_rl'), login:(JSON.parse(localStorage.getItem('dq_meta')||'{}').login||null), gem:JSON.parse(localStorage.getItem('dq_meta')||'{}').gem})"
import datetime
def realday():
    d=datetime.datetime.utcnow()+datetime.timedelta(hours=2); return f"{d.year}-{d.month}-{d.day}"
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio'])
    def run(name,shifts):
        ctx=b.new_context(viewport={'width':390,'height':760}); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
        navs=[]; pg.on('framenavigated',lambda f: navs.append(1))
        res=[]
        for i,sh in enumerate(shifts):
            # same tab/session: re-register init scripts by reloading with a new shift value stored in a cookie-less way
            pg.add_init_script("window.__SH=%d;"%sh) if False else None
            ctx.clear_cookies()
            pg.evaluate("s=>sessionStorage.setItem('__sh',String(s))",sh) if i>0 else None
            pg.goto('http://127.0.0.1:8765/index.html?t%d'%i); time.sleep(4)
            r=pg.evaluate(Q); r['realdiff_h']=round((r['now']-time.time()*1000)/3600e3,2); r['dayok']=(r['day']==realday()); del r['now']; res.append(r)
        print(name,json.dumps(res,ensure_ascii=False),'navs',len(navs),'errs',errs[:2]); return pg,ctx
    # init script reads the wanted shift from sessionStorage so it can change between loads of the same tab
    INIT="(()=>{ let s=0; try{ s=+(sessionStorage.getItem('__sh')||window.__SH0||0); }catch(e){} const o=Date.now.bind(Date), OD=Date; window.__shift=s; Date.now=()=>o()+window.__shift; window.Date=class extends OD{ constructor(...a){ if(a.length) super(...a); else super(o()+window.__shift); } }; window.Date.now=()=>o()+window.__shift; })();"
    for name,first,shifts in [('normal',0,[0,0]),('ahead2d_then_back',2*864e5,[2*864e5,0,0]),('behind3d',-3*864e5,[-3*864e5,-3*864e5])]:
        ctx=b.new_context(viewport={'width':390,'height':760}); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
        pg.add_init_script("window.__SH0=%d;"%first); pg.add_init_script(INIT); pg.add_init_script(HIDE); res=[]
        for i,sh in enumerate(shifts):
            if i>0: pg.evaluate("s=>sessionStorage.setItem('__sh',String(s))",int(sh))
            pg.goto('http://127.0.0.1:8765/index.html?t%d'%i); time.sleep(4.5)
            r=pg.evaluate(Q); r['diff_h']=round((r['now']-time.time()*1000)/3600e3,2); r['dayok']=(r['day']==realday()); del r['now']; res.append(r)
        # mid-session clock change
        pg.evaluate("()=>{ window.__shift+=5*864e5; }"); time.sleep(.3); r=pg.evaluate(Q); mid=round((r['now']-time.time()*1000)/3600e3,2)
        pg.evaluate("()=>CLK.sync()"); time.sleep(1.5); r=pg.evaluate(Q); mid2=round((r['now']-time.time()*1000)/3600e3,2)
        print(name); [print('   ',json.dumps(x,ensure_ascii=False)) for x in res]; print('    mid-session +5d → diff_h',mid,'after sync',mid2,'errs',errs[:2])
        ctx.close()
finally:
    srv.kill()
