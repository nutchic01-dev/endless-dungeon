from playwright.sync_api import sync_playwright
import time,subprocess,sys,re
srv=subprocess.Popen([sys.executable,'-m','http.server','8767','--bind','127.0.0.1','-d','/home/claude/game'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
INIT=re.search(r'INIT="(.*?)"\n',open('/home/claude/sim/lf.py').read()).group(1)
JS="""()=>{ const h=document.querySelector('[data-act=settings]'); if(!h) return 'no settings btn'; h.click(); for(let i=0;i<8;i++){ const v=document.querySelector('[data-act=vertap]'); if(!v) return 'no vertap'; v.click(); }
  const d=document.querySelector('[data-act=devopen]'); if(!d) return 'dev menu: CLOSED'; d.click(); const g=document.querySelector('[data-act=devgive][data-k=tickets]'); g.click(); const m=JSON.parse(localStorage.getItem('dq_meta')); return 'dev menu: OPEN, tickets='+m.tickets+' devflag='+m.dev; }"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio','--host-resolver-rules=MAP nutchic01-dev.github.io 127.0.0.1, MAP copy.example.com 127.0.0.1'])
    for url in ['file:///home/claude/game/index.html','http://127.0.0.1:8767/index.html','http://nutchic01-dev.github.io:8767/index.html','http://copy.example.com:8767/index.html']:
        pg=b.new_page(viewport={'width':390,'height':760}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:150])); pg.add_init_script(INIT)
        pg.goto(url); pg.wait_for_timeout(3500)
        pg.evaluate("()=>{ const m=loadMeta(); m.name='ทดสอบ'; m.tut={home:1}; m.login={last:dayKey(),streak:1}; storeMeta(m); }"); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_timeout(3500)
        print(url.split('/')[2] or 'file', '→', pg.evaluate(JS), errs[:1]); pg.close()
finally: srv.kill()
