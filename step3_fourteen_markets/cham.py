import numpy as np, pickle, math, collections, itertools
exec(open('trend.py').read().split("Y=('2023'")[0])     # reuse B, bars(), run(), tstat()
Y=('2023','2024','2025','2026')
SY=sorted(B)
PS=[(15,7),(20,10),(25,12),(30,15),(40,20)]
TR={(s,p):run(s,60,p[0],p[1]) for s in SY for p in PS}
months=sorted(set(str(t)[:7] for s in SY for t in B[s]['t'][::2000]))
def mret(tr):
    d=collections.defaultdict(float)
    for r in tr: d[str(r[0])[:7]]+=r[3]          # by ENTRY month
    return d
def closed_before(tr,m,L):
    # sum of R of trades CLOSED in the L months before month m
    i=months.index(m); win=set(months[max(0,i-L):i]); return sum(r[3] for r in tr if str(r[4])[:7] in win)
def summarize(name,series):
    ks=[k for k,_ in series]; v=np.array([x for _,x in series])
    ys=[sum(x for k,x in series if k[:4]==y) for y in Y]; eq=np.cumsum(v); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    print('  %-52s total %+7.1f R | per year %s | months + %d of %d | t%+.1f | worst drop %.0f R'%(name,v.sum(),' '.join('%+6.1f'%y for y in ys),int((v>0).sum()),len(v),tstat(v),dd))
print('IDEA 1 — CHAMELEON ON MARKETS: every month keep only the K markets where the rule worked best in the last L months, trade them next month')
M={s:mret(TR[(s,(20,10))]) for s in SY}
for L in (6,12):
    start=months.index('2023-01')+L+ (9 if False else 0)
    ms=months[L+1:]
    base=[(m,sum(M[s][m] for s in SY)) for m in ms]
    summarize('all 14 markets, no choosing (same months, L=%d)'%L,base)
    for K in (3,5):
        ser=[]; picks=collections.Counter()
        for m in ms:
            sc=sorted(SY,key=lambda s:-closed_before(TR[(s,(20,10))],m,L))[:K]
            for s in sc: picks[s]+=1
            ser.append((m,sum(M[s][m] for s in sc)))
        summarize('best %d of last %d months'%(K,L),ser)
        print('       most often picked:',', '.join('%s %d'%(s[:6],n) for s,n in picks.most_common(6)))
        ser=[(m,sum(M[s][m] for s in sorted(SY,key=lambda s:closed_before(TR[(s,(20,10))],m,L))[:K])) for m in ms]
        summarize('WORST %d of last %d months (control)'%(K,L),ser)
print('\nIDEA 2 — CHAMELEON ON SETTINGS: for each market, every month use the setting (15/7 ... 40/20) that worked best in the last 12 months')
ms=months[13:]
fixed=[(m,sum(mret(TR[(s,(20,10))])[m] for s in SY)) for m in ms]; summarize('fixed 20/10, all markets',fixed)
ad=[]
MM={(s,p):mret(TR[(s,p)]) for s in SY for p in PS}
for m in ms:
    tot=0
    for s in SY:
        p=max(PS,key=lambda p:closed_before(TR[(s,p)],m,12)); tot+=MM[(s,p)][m]
    ad.append((m,tot))
summarize('adaptive setting, all markets',ad)
g='XAUUSD.sd'
summarize('gold fixed 20/10',[(m,MM[(g,(20,10))][m]) for m in ms])
summarize('gold adaptive setting',[(m,MM[(g,max(PS,key=lambda p:closed_before(TR[(g,p)],m,12)))][m]) for m in ms])
print('\nIDEA 3 — MAIN MARKET + SUPPORT FROM ITS GROUP: take the signal only when the partner markets point the same way (price above/below its own 20-hour average)')
G={'metals':['XAUUSD.sd','XAGUSD.sd'],'US indices':['US30Roll','US500Roll','UT100Roll'],'other indices':['DE40Roll','UK100Roll','JP225Roll'],'oil':['UKOILRoll','USOILRoll'],'dollar pairs':['EURUSD.sd','GBPUSD.sd','USDJPY.sd']}
SIGN={'USDJPY.sd':-1}
state={}
for s in SY:
    t,c,h,l,sp=bars(B[s],60); ma=np.convolve(c,np.ones(20)/20,'valid'); state[s]=(t[19:],np.sign(c[19:]-ma)*SIGN.get(s,1))
def st_at(s,tm):
    t,v=state[s]; i=np.searchsorted(t,tm,side='right')-1
    return v[i] if i>=0 and (tm-t[i]).astype(int)<=180 else 0
print('  %-14s %-10s | all trades            | partners AGREE        | partners DISAGREE'%('group','market'))
agg={'agree':[], 'dis':[]}
for gname,ms_ in G.items():
    for s in ms_:
        tr=TR[(s,(20,10))]; a=[];d=[]
        for r in tr:
            peers=[st_at(p,r[0]) for p in ms_ if p!=s]; want=r[1]*SIGN.get(s,1)
            (a if all(x==want for x in peers) else d).append(r)
        f=lambda L:'%+.3f R (t%+.1f,n%3d)'%(np.mean([x[3] for x in L]),tstat([x[3] for x in L]),len(L)) if len(L)>20 else '      -          '
        print('  %-14s %-10s | %s | %s | %s'%(gname,s,f(tr),f(a),f(d)))
        agg['agree']+=a; agg['dis']+=d
for k in ('agree','dis'):
    L=agg[k]; ys=[sum(x[3] for x in L if str(x[0])[:4]==y) for y in Y]
    print('  ALL groups, partners %-8s: n=%d avg %+.3f R (t%+.1f) | per year %s = %+.1f'%(k.upper(),len(L),np.mean([x[3] for x in L]),tstat([x[3] for x in L]),' '.join('%+6.1f'%y for y in ys),sum(ys)))
