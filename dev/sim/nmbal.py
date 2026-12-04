from playwright.sync_api import sync_playwright
import time, sys
src=open('/home/claude/sim/htbal2.py').read()
exec(src.split("import sys\nREL=1")[0])
HPM=float(sys.argv[1]) if len(sys.argv)>1 else 1.25; ATM=float(sys.argv[2]) if len(sys.argv)>2 else 1.15
CASES=[(1,False,'none',0),(3,False,'f100',1),(5,True,'f100',1),(5,True,'f300',1),(5,True,'f450',1)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--mute-audio'])
    pg=b.new_page(viewport={'width':375,'height':740}); pg.goto('file:///home/claude/game/index.html?cbt=1'); time.sleep(1.5)
    pg.evaluate("()=>{ SND.set.voice=0; SND.set.mus=0; SND.set.sfx=0; }")
    for st,form,pr,REL in CASES:
        r=pg.evaluate("""([st,form,P,REL,HPM,ATM])=>{ const m=loadMeta(); m.chars={}; const ids=Object.keys(ALLCHARS);
          const mk=id=>{ if(!P) return []; const gear={}; (P.gs||[]).forEach((x,i)=>gear['g'+i]=x[0]==='acc'?{name:'a',r:x[2],plus:x[3],acc:x[1],slot:'acc'}:{name:'x',r:3,plus:P.pl,set:x[1],slot:x[0]});
            return [{power:1,lv:100,floor:1,boss:1,st:{maxhp:P.hp,atk:P.atk,matk:P.atk,def:P.atk*0.7,mdef:P.atk*0.6,cri:P.cri,cridmg:P.cd,pen:P.pen,spd:100,type:'phy'},gear,skills:[{name:'a',lv:4},{name:'b',lv:4}],passives:Array(P.pas).fill('vital')}]; };
          ids.forEach(id=>m.chars[id]={star:st,form,recs:mk(id),main:0}); m.htn=null; m.relics=REL?ids.map(id=>({uid:'r'+id,id,t:4,lv:10,subs:[{k:'cri',v:6},{k:'spd',v:4}],on:id})):[]; window.__nm.nmAuto(m); storeMeta(m);
          window.__nm.NM_CFG.hp=HPM; window.__nm.NM_CFG.atk=ATM;
          const run=(f,ph)=>{ window.__nm.nmFight(f,ph); const F=window.__ht.F(); clearInterval(F.iv); let n=0; while(!F.done && n<6000){ window.__ht.htTick(); n++; } return [F.win, F.maxChain||0]; };
          let last=0, lose=0, f=1, stuck='', ch=0; while (f<=100){ const a=run(f,1); let ok=a[0], why='ทีม1'; if (ok){ const b2=run(f,2); ok=b2[0]; why='ทีม2'; ch=Math.max(ch,a[1],b2[1]); }
            if (ok){ last=f; f++; lose=0; } else { lose++; stuck=why; if (lose>=3) break; } }
          return [last, stuck, 'maxChain '+ch]; }""",[st,form,PROF[pr],REL,HPM,ATM])
        print(st,form,pr,'->',r,flush=True)
    b.close()
