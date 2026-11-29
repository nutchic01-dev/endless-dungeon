from playwright.sync_api import sync_playwright
import re,json
INIT=re.search(r'INIT="(.*?)"\n',open('/home/claude/sim/lf.py').read()).group(1)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio','--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':760}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200])); pg.on('console',lambda m: errs.append('C:'+m.text[:150]) if m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text else None)
    pg.add_init_script(INIT); pg.goto('file:///home/claude/game/index.html'); pg.wait_for_timeout(2000)
    pg.mouse.click(5,5); pg.wait_for_timeout(300)
    st=lambda: pg.evaluate("()=>{ const s=SND._st(); return [s.track,s.step,+s.lev.toFixed(2),+s.vd.toFixed(2),s.state]; }")
    # stop the game's own track chooser from interfering
    pg.evaluate("()=>{ window.__keep=SND.music; }")
    seq=[('adv:forest',3000),('battle:forest',1500),('adv:forest',1200),('battle:forest',1200),('boss:forest',1500),('town',1000),('adv:forest',800)]
    for k,w in seq:
        pg.evaluate("k=>{ const id=setInterval(()=>SND.music(k),20); setTimeout(()=>clearInterval(id),%d); }"%(w-50),k); pg.wait_for_timeout(w); print(k, st())
    names=pg.evaluate("()=>{ const n=['click','hit','crit','slash','heavy','fire','ice','thunder','dark','arrow','enemy','charge','ulthit','boom','kill','magic','heal','combo','dodge','revive','coin','upgrade','levelup','pull','reveal','legend','ult','win','lose','start','error','open']; n.forEach((x,i)=>setTimeout(()=>{ SND.sfx(x); SND.sfx(x,0.5); },i*70)); return n.length; }")
    pg.wait_for_timeout(2600); print('sfx fired',names,'after dips',st())
    print('atkSnd',pg.evaluate("()=>[atkSnd({cls:'archer',el:'fire'}),atkSnd({cls:'mage',el:'fire'}),atkSnd({cls:'mage',el:'water'}),atkSnd({cls:'support',el:'light'}),atkSnd({cls:'tank',el:'earth'}),atkSnd({cls:'warrior',el:'dark'}),atkSnd({cls:'assassin'})]"))
    pg.wait_for_timeout(2500); print('dips released →',st())
    pg.evaluate("()=>{ window.a1=new Audio('art/vo/pick_leo.mp3'); voDuck(a1); a1.play(); }"); pg.wait_for_timeout(700); print('voice playing →',st())
    pg.evaluate("()=>{ a1.pause(); window.a2=new Audio('art/vo/pick_luna.mp3'); voDuck(a2); a2.play(); }"); pg.wait_for_timeout(700); print('second voice (first paused) →',st())
    pg.evaluate("()=>SND.sfx('legend')"); pg.wait_for_timeout(300); print('reward sfx during voice →',st())
    pg.wait_for_timeout(4000); print('after voice ends →',st(), pg.evaluate("()=>[a2.ended,a2.currentTime]"))
    print('errs',errs[:5])
