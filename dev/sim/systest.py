from playwright.sync_api import sync_playwright
import re,json
INIT=re.search(r'INIT="(.*?)"\n',open('/home/claude/sim/lf.py').read()).group(1)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio'])
    pg=b.new_page(viewport={'width':390,'height':820}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:300])); pg.on('console',lambda m: errs.append('C:'+m.text[:200]) if m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text else None)
    pg.add_init_script(INIT.replace("#tut{display:none!important}","#tut{display:none!important}")); pg.goto('file:///home/claude/game/index.html'); pg.wait_for_timeout(1500)
    # fresh player: first load claimed day 1
    print('boot login:',pg.evaluate("()=>{ const m=loadMeta(); return {login:m.login, mis:m.mis&&{pts:m.mis.pts,c:m.mis.c}, gem:m.gem, tickets:m.tickets}; }"))
    pg.evaluate("""()=>{ const m=loadMeta(); m.name='ทดสอบ'; m.tut={home:1};
      ['leo','mira','ignis','lumina','raven','coral'].forEach((id,i)=>{ if(ALLCHARS[id]) m.chars[id]={star:1+i%5,form:i===5,recs:[],main:0}; });
      m.skins={leo_l:true,mira_n:true}; delete m.arena; m.relics=[{uid:'a',id:'leo',t:4,lv:1,subs:[]},{uid:'b',id:'mira',t:1,lv:1,subs:[]}];
      bookState(m).mk={'สไลม์':150,'หมาป่า':3}; storeMeta(m); }""")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{ const m=loadMeta(); ['chest','run','run','run','ht','ht','ht','dragon','gacha'].forEach(k=>misAdd(m,k,1)); storeMeta(m); }")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.screenshot(path='t_home.png')
    click=lambda sel: pg.evaluate("(s)=>{ const e=document.querySelector(s); if(e){ e.click(); return true; } return false; }",sel)
    print('open mission:',click('[data-act=imission]')); pg.wait_for_timeout(400)
    print('mission page:',pg.evaluate("()=>({head:(document.querySelector('.hubhead b')||{}).innerText, pts:(document.querySelector('.mspt')||{}).innerText, rows:[...document.querySelectorAll('.msrow')].map(e=>e.innerText.split(String.fromCharCode(10)).join(' ')), chests:[...document.querySelectorAll('.msch')].map(e=>e.className+':'+e.innerText.split(String.fromCharCode(10)).join(' '))})"))
    pg.screenshot(path='t_mis.png')
    before=pg.evaluate("()=>{ const m=loadMeta(); return [m.gem,m.tickets,m.dust,Math.round(m.idle.gold)]; }")
    for i in range(5): click('.msch.ok'); pg.wait_for_timeout(120)
    after=pg.evaluate("()=>{ const m=loadMeta(); return [m.gem,m.tickets,m.dust,Math.round(m.idle.gold),m.mis.got,m.mis.pts,m.mis.wp]; }")
    print('daily claim: before',before,'after',after, 'msg',pg.evaluate("()=>(document.querySelector('.hubmsg')||{}).innerText"))
    click('[data-act=mstab][data-k=week]'); pg.wait_for_timeout(200); pg.screenshot(path='t_week.png')
    click('[data-act=mstab][data-k=login]'); pg.wait_for_timeout(200); pg.screenshot(path='t_login.png')
    print('login cells:',pg.evaluate("()=>[...document.querySelectorAll('.lgd')].map(e=>e.className.replace('lgd','').trim()+'|'+e.innerText.split(String.fromCharCode(10)).join(' '))"))
    click('[data-act=mstab][data-k=day]'); pg.wait_for_timeout(200)
    print('go button → nest:',click('[data-act=msgo][data-a=nestopen]')); pg.wait_for_timeout(700); print('  now at:',pg.evaluate("()=>[(document.querySelector('.hubhead b')||{}).innerText, document.querySelector('.overlay')&&document.querySelector('.overlay').className]"))
    pg.evaluate("()=>{ const e=document.querySelector('[data-act=hub][data-k=\"\"]'); if(e) e.click(); }"); pg.wait_for_timeout(400); click('[data-act=imission]'); pg.wait_for_timeout(300); print('go → arena:',click('[data-act=msgo][data-a=arnopen]')); pg.wait_for_timeout(700); print('  now at:',pg.evaluate("()=>[(document.querySelector('.hubhead b')||{}).innerText, document.querySelector('.overlay')&&document.querySelector('.overlay').className]"))
    # book
    pg.evaluate("()=>{ const e=document.querySelector('[data-act=hub][data-k=chars]'); if(e) e.click(); }"); pg.wait_for_timeout(400)
    print('book btn on chars page:',click('[data-act=bkopen]')); pg.wait_for_timeout(400)
    for tab in ['hero','mon','skin','relic']:
        click(f'[data-act=bktab][data-k={tab}]'); pg.wait_for_timeout(300)
        info=pg.evaluate("()=>({head:(document.querySelector('.bkhead b')||{}).innerText, btn:(document.querySelector('.bkhead .mini')||{}).innerText, cells:document.querySelectorAll('.bkc').length, dots:document.querySelectorAll('.bkc .rdot').length})")
        m0=pg.evaluate("()=>{ const m=loadMeta(); return [m.gem,m.gsh||0,m.medals]; }")
        pg.screenshot(path=f't_bk_{tab}.png')
        click('[data-act=bkall]'); pg.wait_for_timeout(200)
        m1=pg.evaluate("()=>{ const m=loadMeta(); return [m.gem,m.gsh||0,m.medals]; }")
        again=pg.evaluate("()=>(document.querySelector('.bkhead .mini')||{}).innerText")
        print(tab,info,'gain gem/gsh/medal',[m1[i]-m0[i] for i in range(3)],'| after:',again,'|',pg.evaluate("()=>(document.querySelector('.hubmsg')||{}).innerText"))
    click('[data-act=bktab][data-k=mon]'); pg.wait_for_timeout(200); click('[data-act=bkpop][data-k="สไลม์"]'); pg.wait_for_timeout(300); pg.screenshot(path='t_bk_monpop.png')
    print('mon popup:',pg.evaluate("()=>[...document.querySelectorAll('.pop .pop-r')].map(e=>e.innerText.split(String.fromCharCode(10)).join(' = '))")); click('[data-act=bkpopc]')
    click('[data-act=bktab][data-k=relic]'); pg.wait_for_timeout(200); click('[data-act=bkpop][data-k=leo]'); pg.wait_for_timeout(200); print('relic popup:',pg.evaluate("()=>[...document.querySelectorAll('.pop .pop-r')].map(e=>e.innerText.split(String.fromCharCode(10)).join(' = '))")); click('[data-act=bkpopc]')
    click('[data-act=bktab][data-k=skin]'); pg.wait_for_timeout(200); click('[data-act=bkpop][data-t=skin]'); pg.wait_for_timeout(200); print('skin popup:',pg.evaluate("()=>[...document.querySelectorAll('.pop .pop-r')].map(e=>e.innerText.split(String.fromCharCode(10)).join(' = '))")); click('[data-act=bkpopc]')
    click('[data-act=bktab][data-k=hero]'); pg.wait_for_timeout(200); click('[data-act=cpop][data-k=leo]'); pg.wait_for_timeout(400); print('hero popup open:',pg.evaluate("()=>!!document.querySelector('.pop.cpop .ctabs')")); pg.screenshot(path='t_bk_heropop.png'); click('[data-act=cclose]')
    # pvp shop
    click('[data-act=hub][data-k=shop]'); pg.wait_for_timeout(300); click('[data-act=shtab][data-k=pvp]'); pg.wait_for_timeout(400); pg.evaluate("()=>{ const m=loadMeta(); if(m.arena){ m.arena.coin=900; storeMeta(m);} }"); click('[data-act=shtab][data-k=gem]'); pg.wait_for_timeout(200); click('[data-act=shtab][data-k=pvp]'); pg.wait_for_timeout(400); pg.screenshot(path='t_pvp.png')
    print('pvp items:',pg.evaluate("()=>[...document.querySelectorAll('.arsit')].map(e=>e.innerText.split(String.fromCharCode(10)).join(' | '))"))
    g0=pg.evaluate("()=>loadMeta().gsh||0"); click('[data-act=arnbuy][data-k=gsh]'); pg.wait_for_timeout(300)
    print('buy gsh:',g0,'→',pg.evaluate("()=>{ const m=loadMeta(); return [m.gsh, m.arena.coin, (document.querySelector('.arshop .hubmsg')||{}).innerText]; }"))
    # system menu
    click('[data-act=hub][data-k=""]'); pg.wait_for_timeout(500); click('[data-act=syso]'); pg.wait_for_timeout(300)
    print('sys menu has:',pg.evaluate("()=>[...document.querySelectorAll('.sysi b')].map(e=>e.innerText).filter(t=>/ภารกิจ|สมุด|ร้านค้า/.test(t))")); pg.screenshot(path='t_sys.png')
    click('[data-act=sysgo][data-a=bkopen]'); pg.wait_for_timeout(500); print('sys→book:',pg.evaluate("()=>(document.querySelector('.hubhead b')||{}).innerText"))
    print('ERRS',errs[:6])
