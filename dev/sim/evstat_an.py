import json,collections
R=json.load(open('ev.json')); n=len(R)
print('runs',n,'floors',sorted(r['floor'] for r in R)[::5],'routes',dict(collections.Counter(r['route'] for r in R)))
tot=collections.Counter(); bytype=collections.Counter()
for r in R:
    for k,v in r['T'].items(): tot[k]+=v; bytype[k.split(' | ')[0]]+=v
print('per-run by type:',{k:round(v/n,1) for k,v in bytype.most_common()})
grp=collections.defaultdict(list)
for k,v in tot.items(): grp[k.split(' | ')[0]].append((round(v/n,1),k.split(' | ')[1]))
for t in ['training','bad','gold','rest','chest','stone','goodMon','badMon','rune','mStat','mSkill','mPotion','mEquip','offer']:
    print(t,sorted(grp[t],reverse=True)[:9])
print('--- per route')
for r in R[:10]:
    print(r['route'],r['floor'],{k.split(' | ')[1]:v for k,v in r['T'].items() if k.startswith('route |')}, 'Q',r['Q'],'mainq',r['rq'],r['rqd'],'D',r['D'],'gold',int(r['gold']))
D=collections.Counter()
for r in R:
    for k,v in r['D'].items(): D[k]+=v
print('destiny totals',dict(D),'runs with done',sum(1 for r in R if r['D']['done']),'runs trig',sum(1 for r in R if r['D']['trig']))
print('side quests per run',sum(len(r['Q']) for r in R)/n,'mainq done',sum(r['rqd'] for r in R))
