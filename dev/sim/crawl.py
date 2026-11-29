from playwright.sync_api import sync_playwright
import time,re,random,json,sys
INIT=re.search(r'INIT="(.*?)"\n',open('/home/claude/sim/lf.py').read()).group(1)
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1; random.seed(seed)
errs={}; fails={}; last=[]
def rec(d,k):
    d.setdefault(k,[0,list(last[-4:])]); d[k][0]+=1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--mute-audio'])
    pg=b.new_page(viewport={'width':390,'height':760})
    pg.on('pageerror',lambda e: rec(errs,str(e)[:300]))
    pg.on('console',lambda m: rec(errs,'console:'+m.text[:200]) if m.type=='error' and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.on('requestfailed',lambda r: rec(fails,r.url.split('/')[-1][:80]) if r.url.startswith('file:') else None)
    pg.add_init_script(INIT)
    pg.goto('file:///home/claude/game/index.html'); time.sleep(1.5)
    for i in range(3):
        pg.evaluate("""()=>{ const m=loadMeta(); m.name='ผู้ทดสอบ'; m.tut={home:1}; m.login={last:dayKey(),streak:1}; m.gem=5000; m.gold=5e6; m.idle.st=4; m.idle.sub=4; m.idle.best=90;
          const gear={}; [['weapon','brave'],['helm','brave'],['armor','brave'],['boots','brave']].forEach((x,i)=>gear['g'+i]={name:'x',r:3,plus:6,set:x[1],slot:x[0]});
          Object.keys(ALLCHARS).forEach((id,i)=>{ m.chars[id]={star:1+i%5,form:i%4==0,main:0,sh:200,recs:i%3?[{power:1,lv:100,floor:350,boss:300,st:{maxhp:9000,atk:1500,matk:1500,def:1000,mdef:900,cri:22,cridmg:205,pen:10,spd:105,type:'phy'},gear,skills:[{name:'a',lv:4},{name:'b',lv:4}],passives:['vital','vital']}]:[]}; });
          const T=Object.keys(ALLCHARS).slice(0,5); m.relics=T.map(id=>({uid:'r'+id,id,t:2,lv:5,subs:[{k:'cri',v:4}],on:id})); m.ht={best:12,team:T.slice(),en:999}; m.tickets=300; m.medals=5000; m.dust=3000; m.sktix=50; m.rtix=50; storeMeta(m); }"""); time.sleep(.8)
        pg.goto(f'file:///home/claude/game/index.html?y{i}'); time.sleep(3)
        if pg.evaluate("()=>loadMeta().name")=='ผู้ทดสอบ': break
    t0=time.time(); n=0
    while time.time()-t0<float(sys.argv[2] if len(sys.argv)>2 else 150):
        els=pg.evaluate("""()=>{ const o=[]; document.querySelectorAll('[data-act]').forEach((e,i)=>{ const r=e.getBoundingClientRect(); if(r.width>2&&r.height>2&&r.top<760&&r.bottom>0&&r.left<390&&r.right>0){ const c=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2); if(c&&(c===e||e.contains(c)||c.closest('[data-act]')===e)) o.push([e.dataset.act,r.left+r.width/2,r.top+r.height/2,e.dataset.k||'']); } }); return o; }""")
        els=[e for e in els if e[0] not in ('logout','reset','wipe','delsave')]
        if not els:
            pg.mouse.click(195,380); time.sleep(.3); n+=1
            if n%20==0: pg.goto(f'file:///home/claude/game/index.html?r{n}'); time.sleep(2.5)
            continue
        seen=set(x.split(':')[0] for x in last); w=[25 if x[0] not in seen else 1 for x in els]; e=random.choices(els,weights=w)[0]; last.append(e[0]+':'+e[3])
        try: pg.mouse.click(e[1],e[2])
        except Exception as x: rec(errs,'click:'+str(x)[:100])
        n+=1; time.sleep(.12)
        if n%400==0: pg.goto(f'file:///home/claude/game/index.html?r{n}'); time.sleep(2.5)
    print('clicks',n,'acts',len(set(last)))
    print('ERRS',json.dumps(errs,ensure_ascii=False,indent=1))
    print('FAILS',json.dumps({k:v[0] for k,v in fails.items()},ensure_ascii=False))
    open(f'/tmp/acts{seed}.json','w').write(json.dumps(sorted(set(x.split(':')[0] for x in last))))
