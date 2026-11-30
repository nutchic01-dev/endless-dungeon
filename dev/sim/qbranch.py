from playwright.sync_api import sync_playwright
import re,json
INIT=re.search(r'INIT="(.*?)"\n',open('/home/claude/sim/lf.py').read()).group(1)
JS=r"""()=>{ UI.playBattle=(res,mons,finish)=>{ finish(); }; const out=[], errs=[];
  const fresh=(weak)=>{ newRun(true); S.phase='walk'; S.floor=120; S.lv=130; S.gold=50000; if(!weak){ S.train.hp+=5e7; S.train.atk+=3e6; S.train.matk+=3e6; } S.hp=stats().maxhp; S.route='caravan'; };
  const drain=()=>{ let g=0; while(S.phase==='event'&&S.ev&&g++<5){ const c=S.ev.choices.filter(c=>!c.disabled)[0]; if(!c) break; const e=S.ev; c.fn(); if(S.ev===e) break; } };
  for (const id of ['bounty','mapper']) for (const weak of [0,1]) for (let a=0;a<3;a++) for (let b=0;b<3;b++) for (let c=0;c<2;c++){
    try{ fresh(weak); S.q={id,step:0,next:S.floor}; const path=[a,b,c], log=[]; let g=0;
      while(S.q && S.q.id===id && g<8){ const st=S.q.step; S.floor=Math.max(S.floor,S.q.next); const e=questEvent(); if(!e) break; S.ev=e; S.phase='event'; const ch=e.choices[Math.min(path[Math.min(st,2)],e.choices.length-1)]; if (ch.disabled){ log.push('disabled'); break; }
        S.result=null; ch.fn(); log.push(st+':'+ch.label.slice(0,14)+' => '+((S.result&&S.result.text)||(S.ev&&S.ev.title)||'').replace(/\n/g,' ').slice(0,70)); if (S.phase==='event'&&S.ev&&S.ev!==e) drain(); g++; }
      out.push(id+(weak?' [weak] ':' ')+path.join('')+' | '+log.join(' || ')+' | q='+(S.q?JSON.stringify(S.q).slice(0,60):'end')+' done='+((S.qDone||[]).includes(id)));
      if (!isFinite(S.gold)||S.gold<0||!isFinite(S.hp)) errs.push('bad state '+id+path);
    }catch(e){ errs.push(id+[a,b,c]+' THROW '+e+' '+(e.stack||'').split('\n')[1]); } }
  const rt=[];
  for (const r of Object.keys(ROUTES)) for (const k of ROUTES[r].ev) for (const weak of [0,1]) for (let i=0;i<4;i++){
    try{ fresh(weak); S.route=r; let e=null, g=0; while(g++<60){ S.rtN={}; S.rtLast=null; const x=routeEvent(S.floor); if (S.rtLast===k){ e=x; break; } }
      if(!e){ errs.push('never '+r+k); continue; } if(i>=e.choices.length) continue; const ch=e.choices[i]; if(ch.disabled){ rt.push(r+'/'+k+' '+i+' disabled'); continue; } S.ev=e; S.phase='event'; S.result=null; ch.fn(); const t=((S.result&&S.result.text)||(S.ev&&S.ev!==e&&('→ '+S.ev.title))||'(mini)'); if (S.phase==='event'&&S.ev&&S.ev!==e&&!S.ev.mini) drain();
      if (['toll','pilgrim','grave','fruit','avalanche','mirror','master'].includes(k)) rt.push(r+'/'+k+(weak?' [weak] ':' ')+ch.label.slice(0,16)+' => '+String(t).replace(/\n/g,' ').slice(0,90));
      if (!isFinite(S.gold)||S.gold<0||!isFinite(S.hp)||S.hp<=0) errs.push('bad state '+r+k+i);
    }catch(e){ errs.push(r+'/'+k+i+' THROW '+e+' '+(e.stack||'').split('\n')[1]); } }
  // caps
  fresh(0); S.route='wild'; S.rtN={}; const seq=[]; for(let i=0;i<14;i++){ if(!rtAvail().length){ seq.push('END'); break; } routeEvent(S.floor); seq.push(S.rtLast); }
  // destiny pick distribution
  const dp=(own)=>{ const c={sp:0,hid:0}; const real=loadMeta; const sps=Object.keys(ALLCHARS).filter(id=>ALLCHARS[id].tier==='sp'); for(let i=0;i<4000;i++){ S.destHero=null; S.char=ALLCHARS[Object.keys(ALLCHARS).find(id=>ALLCHARS[id].tier==='n')].c; c[ALLCHARS[destinyPick()].tier]++; } return c; };
  const m=loadMeta(); const sps=Object.keys(ALLCHARS).filter(id=>ALLCHARS[id].tier==='sp'); const D={};
  D.own0=dp(); sps.slice(0,3).forEach(id=>m.chars[id]={star:1,form:false,recs:[],main:0}); storeMeta(m); D.own3=dp(); sps.forEach(id=>m.chars[id]={star:1,form:false,recs:[],main:0}); storeMeta(m); D.ownAll=dp();
  return {out,errs,rt,seq,D, rid:RIDDLES.map(r=>r.length).join('')}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio'])
    pg=b.new_page(); pe=[]; pg.on('pageerror',lambda e: pe.append(str(e)[:200])); pg.add_init_script(INIT); pg.goto('file:///home/claude/game/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{ SND.set.voice=0; SND.set.mus=0; SND.set.sfx=0; }")
    r=pg.evaluate(JS)
    print('ERRS',r['errs'],pe); print('caps seq',r['seq']); print('destiny',r['D'],'riddles',r['rid'])
    seen=set()
    for o in r['out']:
        k=o.split(' | ')[1]
        if k in seen: continue
        seen.add(k); print(o[:520])
    print('---'); 
    seen=set()
    for o in r['rt']:
        if o in seen: continue
        seen.add(o); print(o)
