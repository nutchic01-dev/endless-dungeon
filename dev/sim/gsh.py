from playwright.sync_api import sync_playwright
import re,json
INIT=re.search(r'INIT="(.*?)"\n',open('/home/claude/sim/lf.py').read()).group(1)
SHIFT="(()=>{ const o=Date.now.bind(Date), OD=Date, D=%d; Date.now=()=>o()+D; window.Date=class extends OD{ constructor(...a){ if(a.length) super(...a); else super(o()+D); } }; window.Date.now=()=>o()+D; window.Date.parse=OD.parse; window.Date.UTC=OD.UTC; })();"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio'])
    for name,shift in [('now (before 05:00 Nov 30)',0),('+8h (after 05:00)',8*3600e3)]:
        pg=b.new_page(viewport={'width':390,'height':760}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(SHIFT%shift); pg.add_init_script(INIT); pg.goto('file:///home/claude/game/index.html'); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ const m=loadMeta(); m.name='ทดสอบ'; m.tut={home:1}; m.login={last:dayKey(),streak:1}; m.chars.leo={star:1,form:false,recs:[],main:0}; m.chars.mira={star:5,form:false,recs:[],main:0}; m.shards.leo=20; m.shards.mira=0; storeMeta(m); }"); pg.reload(); pg.wait_for_timeout(2500)
        r=pg.evaluate("""()=>{ const out={}; let m=loadMeta(); m.gsh=50; out.leo=[goldNeed(m,'leo'),canStar(m,'leo')]; out.up1=starUp(m,'leo'); out.after1={sh:m.shards.leo,gsh:m.gsh,star:m.chars.leo.star};
          out.leo2=[goldNeed(m,'leo'),canStar(m,'leo')]; out.up2=starUp(m,'leo'); out.after2={sh:m.shards.leo,gsh:m.gsh,star:m.chars.leo.star};
          m.shards.leo=60; m.gsh=5; out.up3=starUp(m,'leo'); out.after3={sh:m.shards.leo,gsh:m.gsh,star:m.chars.leo.star};
          m.gsh=120; out.form=[shardNeed(m,'mira'),goldNeed(m,'mira'),starUp(m,'mira'),m.chars.mira.form,m.gsh]; out.unowned=starUp(m,'ignis'); return out; }""")
        print(name, json.dumps(r,ensure_ascii=False))
        # UI check: popup button text
        pg.evaluate("()=>{ const m=loadMeta(); m.shards.leo=20; m.gsh=50; m.chars.leo.star=1; storeMeta(m); }"); pg.reload(); pg.wait_for_timeout(2500)
        ok=pg.evaluate("""()=>{ const go=a=>{ const e=document.querySelector(a); if(e) e.click(); return !!e; }; go('[data-act=sysgo][data-k=chars]')||go('[data-act=hub][data-k=chars]'); return 1; }""")
        pg.wait_for_timeout(500)
        t=pg.evaluate("""()=>{ const c=document.querySelector('[data-act=cpop][data-k=leo]'); if(!c) return 'no leo card: '+[...document.querySelectorAll('[data-act]')].slice(0,30).map(e=>e.dataset.act+':'+(e.dataset.k||'')).join(','); c.click(); const b=document.querySelector('[data-act=starup]'); if(!b) return 'no starup btn'; const txt=b.innerText.replace(/\\n/g,' | ')+' disabled='+b.disabled; b.click(); const m=loadMeta(); return txt+' → after click star='+m.chars.leo.star+' sh='+m.shards.leo+' gsh='+m.gsh+' msg='+(document.querySelector('.hubmsg,.msg')||{}).innerText; }""")
        print('   UI:',t,'errs',errs[:2])
        pg.evaluate("()=>{ const m=loadMeta(); m.gsh=0; storeMeta(m); }"); pg.reload(); pg.wait_for_timeout(2500)
        ml=pg.evaluate("""()=>{ const st=document.querySelector('[data-act=settings]'); if(st) st.click(); const o=document.querySelector('[data-act=mailopen]'); if(!o) return 'no mail button'; o.click(); const g=document.querySelector('[data-act=mailget][data-k=gift_d5_3011]'); if(!g) return 'day-5 gift NOT listed ('+document.querySelectorAll('[data-act=mailget]').length+' other gifts)';
          const row=g.closest('div').parentElement.innerText.split(String.fromCharCode(10)).join(' | ').slice(0,300); const m0=loadMeta(); g.click(); const m=loadMeta(); const g2=document.querySelector('[data-act=mailget][data-k=gift_d5_3011]');
          return 'listed: '+row+' → gain gsh '+(m.gsh-m0.gsh)+' sktix '+(m.sktix-m0.sktix)+' rtix '+(m.rtix-m0.rtix)+' ; button now disabled='+(g2?g2.disabled:'gone'); }""")
        print('   MAIL:',ml)
        if shift: pg.screenshot(path='/home/claude/work/gsh.png')
        pg.close()
