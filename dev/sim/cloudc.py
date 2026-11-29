from playwright.sync_api import sync_playwright
import time,subprocess,sys,json,re
srv=subprocess.Popen([sys.executable,'-m','http.server','8766','--bind','127.0.0.1','-d','/home/claude/game'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
HIDE="document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#dqload{display:none!important}#tut{display:none!important}';document.head.appendChild(s)});"
UID='u-1'; T1='2026-11-29T01:00:00.000Z'
def meta(best): return {"medals":5,"best":best,"runs":3,"wins":0,"chars":{"leo":{"star":1,"form":False,"recs":[],"main":0}},"name":"ทดสอบ","login":{"last":"x","streak":0}}
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio'])
    def scenario(name, steps):
        ctx=b.new_context(viewport={'width':390,'height':760}); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
        S={'row':{'data':meta(10),'updated_at':T1},'posts':0,'gets':0,'drop':False,'log':[]}
        def h(route):
            rq=route.request; u=rq.url; S['log'].append(rq.method+' '+u.split('.co')[1][:70])
            if '/rest/v1/saves' in u:
                if rq.method=='GET':
                    S['gets']+=1; row=S['row']
                    body=[] if row is None else ([{'updated_at':row['updated_at']}] if 'select=updated_at&' in u else [row])
                    return route.fulfill(status=200,content_type='application/json',body=json.dumps(body))
                if rq.method=='POST':
                    d=json.loads(rq.post_data); S['row']={'data':d['data'],'updated_at':d['updated_at']}; S['posts']+=1
                    if S['drop']: S['drop']=False; return route.abort()
                    return route.fulfill(status=201,content_type='application/json',body='')
            return route.fulfill(status=200,content_type='application/json',body='[]')
        ctx.route(re.compile(r'supabase\.co'),h)
        pg.add_init_script(HIDE)
        pg.goto('http://127.0.0.1:8766/promo/og.jpg')
        pg.evaluate("""([uid,t1,m])=>{ localStorage.setItem('dq_auth',JSON.stringify({access_token:'a',refresh_token:'r',expires_at:Date.now()+3600e3*5,user:{id:uid,email:'t@t.t'}})); localStorage.setItem('dq_cloud_uid',uid); localStorage.setItem('dq_cloud_ts',t1); localStorage.setItem('dq_meta',JSON.stringify(m)); }""",[UID,T1,meta(10)])
        pg.on('framenavigated',lambda f: S['log'].append('NAV '+f.url[-30:])); pg.goto('http://127.0.0.1:8766/index.html'); pg.wait_for_timeout(4*1000)
        out=[]
        for st in steps:
          try:
              if st=='play': pg.evaluate("()=>{ const m=loadMeta(); m.best=(m.best||0)+1; storeMeta(m); }"); pg.wait_for_timeout(.2*1000); pg.evaluate("()=>window.__dqCloud.push()"); pg.wait_for_timeout(1.2*1000)
              elif st=='other': S['row']={'data':meta(99),'updated_at':'2026-11-29T00:30:00.000Z'}   # another device wrote (its clock is even behind)
              elif st=='expire': pg.evaluate("()=>{}"); pg.wait_for_timeout(0*1000)
              elif st=='drop': S['drop']=True
              elif st=='visible': pg.evaluate("()=>document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1.2*1000)
              elif st=='pickcloud': pg.click('#dqc'); pg.wait_for_timeout(3*1000)
              elif st=='picklocal': pg.click('#dql'); pg.wait_for_timeout(1.5*1000)
              elif st=='nocache': pg.evaluate("()=>0")
              box=pg.evaluate("()=>{ const d=document.getElementById('dqa'); return d?d.querySelector('h2').textContent:null; }")
              lb=pg.evaluate("()=>JSON.parse(localStorage.getItem('dq_meta')||'{}').best")
              out.append(f"{st}: posts={S['posts']} gets={S['gets']} serverBest={S['row']['data'].get('best')} localBest={lb} box={box}")
          except Exception as e: out.append(st+': EXC '+str(e)[:80]); pg.wait_for_timeout(3*1000)
        print('==',name); [print('   ',o) for o in out]; print('    LOG',S['log']); print('    errs',errs[:2]); ctx.close()
    scenario('normal play', ['play','play'])
    scenario('other device wrote, then play here', ['play','other','visible','play','pickcloud'])
    scenario('other device wrote, keep local', ['other','play','picklocal','play'])
    scenario('lost response then play', ['drop','play','play'])
finally:
    srv.kill()
