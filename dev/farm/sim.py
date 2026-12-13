from playwright.sync_api import sync_playwright
import time,sys,json
cfg=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--allow-file-access-from-files'])
    pg=b.new_page(viewport={'width':400,'height':860}); pg.goto('file:///home/claude/endless-dungeon/farm/index.html'); time.sleep(2)
    r=pg.evaluate("""(cfg)=>{ const g=__g; Object.assign(g.CFG,cfg); g.HEADLESS=true; const out=[]; let simT=0, fights=0, loses=0;
      const marks=[5,15,30,60,120,240,480,960,1920,3840];
      while (marks.length && g.S.best<100){ let n=0; while(!g.B.over && n<4000){ g.sim(0.05); n++; } simT+=g.B.t+1.5; fights++; if (g.B.over===2) loses++;
        if (fights%4===0) g.S.team.filter(Boolean).forEach(id=>g.autoEquip(id));
        if (fights%20===0){ g.S.bag=g.S.bag.filter(it=>{ const worn=Object.values(g.S.heroes).some(h=>Object.values(h.eq).includes(it.u)); if(!worn&&it.r<=1&&!it.sig){ g.S.gold+=20; return false;} return true; });
          while (g.S.tix>0){ g.S.tix--; g.pullHero(); } while (g.S.rtix>0){ g.S.rtix--; g.pullRelic(); } while (g.S.gem>=100){ g.S.gem-=100; g.pullHero(); }
          g.S.team.filter(Boolean).forEach(id=>{ const h=g.S.heroes[id]; while (g.canStar(id)){ h.sh-=g.starNeed(h); h.star++; } Object.values(h.eq).forEach(u=>{ const it=g.itOf(u); let k=0; while (it&&it.plus<10&&k<10){ const c=g.upCost(it); if (g.S.stone>=c.stone&&g.S.gold>=c.gold){ g.S.stone-=c.stone; g.S.gold-=c.gold; it.plus++; } else break; k++; } }); }); }
        // after a loss: farm previous stage 6 times then retry
        if (g.B.over===2){ g.S.farm=6; } let nx=g.B.next; if (g.S.farm>0){ g.S.farm--; nx=Math.max(1,g.S.best); g.S.auto=false; if (g.S.farm===0){ g.S.auto=true; nx=Math.min(100,g.S.best+1); } }
        g.startStage(nx);
        while (marks.length && simT>=marks[0]*60){ const T=g.S.team.filter(Boolean); out.push([marks.shift()+'m', 'best '+g.S.best, 'lv '+g.S.heroes[T[0]].lv, 'stars '+T.map(id=>g.S.heroes[id].star).join(''), 'pw '+g.teamPw(), 'loses '+loses, 'fights '+fights].join(' | ')); } }
      out.push('end '+(simT/60|0)+'m best '+g.S.best+' fights '+fights+' loses '+loses); return out; }""",cfg)
    for x in r: print(x)
