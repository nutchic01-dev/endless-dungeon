from playwright.sync_api import sync_playwright
import time,re,json
INIT=re.search(r'INIT="(.*?)"\n',open('lf.py').read()).group(1)
JS="""async ()=>{ const names=%s, out={}; for (const n of names){ const b=await SND._render(null,2.2,[[n,0.1]]); const L=b.getChannelData(0),R=b.getChannelData(1); let pk=0,ss=0,cnt=0,end=0; for(let i=0;i<L.length;i++){ const a=Math.max(Math.abs(L[i]),Math.abs(R[i])); pk=Math.max(pk,a); if(a>0.003) end=i; } const N=Math.max(1,end-4410); for(let i=4410;i<end;i++){ ss+=L[i]*L[i]; } out[n]=[+pk.toFixed(3), +Math.sqrt(ss/N).toFixed(3), +((end-4410)/44100).toFixed(2)]; } return out; }"""
names=['click', 'hit', 'crit', 'slash', 'heavy', 'fire', 'ice', 'thunder', 'dark', 'arrow', 'enemy', 'charge', 'ulthit', 'boom', 'kill', 'magic', 'heal', 'combo', 'dodge', 'revive', 'coin', 'upgrade', 'levelup', 'pull', 'reveal', 'legend', 'ult', 'win', 'lose', 'start', 'error', 'open']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--mute-audio']); pg=b.new_page(); pg.add_init_script(INIT); pg.goto('file:///home/claude/game/index.html'); time.sleep(1.5)
    r=pg.evaluate(JS%json.dumps(names))
    for k,v in sorted(r.items(),key=lambda x:-x[1][0]): print(f"{k:9s} peak {v[0]:.2f} rms {v[1]:.3f} len {v[2]:.2f}s")
