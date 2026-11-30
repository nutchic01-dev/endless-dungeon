from playwright.sync_api import sync_playwright
import json,re,sys
src=open('/home/claude/sim/lf.py').read()
INIT=re.search(r'INIT="(.*?)"\n',src).group(1)
JS=r"""(N)=>{ const save=UI.playBattle; UI.playBattle=(res,mons,finish)=>{ finish(); };
  const out=[];
  for (let r=0;r<N;r++){ newRun(true); S.phase='walk'; S.train.hp+=5e7; S.train.atk+=3e6; S.train.matk+=3e6; S.hp=stats().maxhp; let same=0, lf=-1; const T={}, seq=[], D={trig:0,fail:0,done:0,hid:0}, Q={}; let g=0, lastQ=null, rqDone=0;
    while(!S.over && g++<6000){ try{
      if (S.pendingClass){ const ks=Object.keys(CHARS); pickClass(ks[Math.floor(Math.random()*ks.length)]); continue; }
      if (S.pendingParty){ const ks=Object.keys(CHARS); pickParty([ks[0],ks[3]]); continue; }
      if (S.pendingAwaken){ const c=awakenCandidates(); awaken(c[0]); continue; }
      if (S.pendingChar){ rollChars(); continue; }
      if (S.reveal){ S.reveal=null; continue; }
      if (S.phase==='walk'){ step(); }
      else if (S.phase==='event'){ const ev=S.ev; const ty=ev.type||'?'; const key=ty+' | '+String(ev.title).replace(/\(\d+\/\d+\)/,'').replace(/<[^>]+>/g,'').trim();
        if (!ev._c){ ev._c=1; T[key]=(T[key]||0)+1; seq.push([S.floor,key]); if (S.q&&S.q.id==='destiny'&&S.q.step===0&&lastQ!==S.q){ lastQ=S.q; D.trig++; if (ALLCHARS[S.q.hero].tier==='hid') D.hid++; } if (S.q&&S.q.id!=='destiny') Q[S.q.id]=1; }
        if (S.floor===lf) same++; else { same=0; lf=S.floor; } const leave=(/^m[A-Z]/.test(ty)||ty==='boss'||same>12||/ตีบวก/.test(ev.title)); const ok=ev.choices.filter(c=>!c.disabled); let cs=leave?ok.filter(c=>c.alt):ok.filter(c=>!c.alt); if(!cs.length) cs=ok; if(!cs.length||same>40){ S.phase='walk'; S.ev=null; continue; } const c=cs[leave?cs.length-1:Math.floor(Math.random()*cs.length)]; const hadD=S.q&&S.q.id==='destiny'; c.fn();
        if (hadD && !S.q){ if ((S.qDone||[]).includes('destiny')) D.done++; else D.fail++; }
        if (S.ev===ev&&S.phase==='event'){ const a=ev.choices.find(c=>c.alt&&!c.disabled); if(a) a.fn(); else { S.phase='walk'; S.ev=null; } }
      } else S.phase='walk';
      if (!S.over) S.hp=stats().maxhp;
      if (S.floor>=350) endRun(false,'cap');
    }catch(e){ S.phase='walk'; S.ev=null; } }
    out.push({route:S.route,floor:S.floor,gold:S.gold,T,D,Q:Object.keys(Q),rq:S.rq?S.rq.step:null,rqd:S.rq&&S.rq.done?1:0,medals:(S.over&&S.over.medals)||0,cls:S.cls,char:S.char&&S.char.id,seq}); }
  UI.playBattle=save; return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio'])
    pg=b.new_page(); pg.add_init_script(INIT); pg.goto('file:///home/claude/game/index.html'); pg.wait_for_timeout(2000)
    pg.evaluate("()=>{ SND.set.voice=0; SND.set.mus=0; SND.set.sfx=0; }")
    res=[]
    for i in range(6): res+=pg.evaluate(JS,7); print(i,len(res),flush=True)
    json.dump(res,open('ev.json','w'),ensure_ascii=False)
    print(pg.evaluate("()=>{ const t={n:0,sp:0,hid:0}; Object.values(ALLCHARS).forEach(a=>t[a.tier]++); return [t, Object.keys(CHAR_LORE).length, Object.keys(ALLCHARS).filter(id=>ALLCHARS[id].tier!=='n'&&CHAR_LORE[id]).map(id=>ALLCHARS[id].tier).join('')] }"))
