# Ran in the chat on 2026-11-25 05:29 UTC (no file name in the chat).
# What it did: Summarize what the four-year data supports: buy side versus sell side, and the best candidate combinations
# Exact code as it was run. Only change: local file paths made generic.

import pickle, numpy as np, math, collections
ALL=pickle.load(open('trend_all.pkl','rb'))
Y=('2023','2024','2025','2026')
def ts(x): x=np.array(x); return x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>5 and x.std()>0 else 0
def port(name,syms,side=None):
    mo=collections.defaultdict(float); n=0; R=[]
    for s in syms:
        for r in ALL[s]:
            if side and r[1]!=side: continue
            mo[str(r[4])[:7]]+=r[3]; n+=1; R.append(r[3])
    ks=sorted(mo); v=np.array([mo[k] for k in ks]); eq=np.cumsum(v); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ys=[sum(x for k,x in zip(ks,v) if k[:4]==y) for y in Y]
    ls=cur=0
    for x in v:
        cur=cur+1 if x<0 else 0; ls=max(ls,cur)
    print('%-44s trades %5d avgR %+.3f (t%+.1f) | total %+7.1f | years %s | months + %d/%d (t%+.1f) | worst month %+.1f | worst drop %.0f | losing months in a row %d'%(name,n,np.mean(R),ts(R),v.sum(),' '.join('%+6.1f'%y for y in ys),int((v>0).sum()),len(v),ts(v),v.min(),dd,ls))
    return v
S=sorted(ALL)
growth=['XAUUSD.sd','XAGUSD.sd','BTCUSD.lv','DE40Roll','UK100Roll','JP225Roll','US30Roll','US500Roll','UT100Roll']
other=['EURUSD.sd','GBPUSD.sd','USDJPY.sd','UKOILRoll','USOILRoll']
port('ALL 14, both directions',S)
port('ALL 14, BUY side only',S,1)
port('ALL 14, SELL side only',S,-1)
print()
port('gold+silver+bitcoin+6 indices, BUY only',growth,1)
port('gold+silver+bitcoin+6 indices, SELL only',growth,-1)
port('currencies + oil, BUY only',other,1)
port('currencies + oil, SELL only',other,-1)
print()
port('gold both directions',['XAUUSD.sd'])
port('gold + DE40 + bitcoin, both directions',['XAUUSD.sd','DE40Roll','BTCUSD.lv'])
port('gold + DE40 + bitcoin, BUY only',['XAUUSD.sd','DE40Roll','BTCUSD.lv'],1)
print('\nper market, BUY side only (sum R by year):')
for s in S:
    L=[r for r in ALL[s] if r[1]>0]; ys=[sum(r[3] for r in L if str(r[0])[:4]==y) for y in Y]
    print('  %-10s n=%3d avg %+.3f (t%+.1f) | %s = %+6.1f'%(s,len(L),np.mean([r[3] for r in L]),ts([r[3] for r in L]),' '.join('%+6.1f'%y for y in ys),sum(ys)))
# last 3.3 months when markets fell
for nm,syms,side in (('growth BUY only',growth,1),('ALL both',S,None)):
    v=sum(r[3] for s in syms for r in ALL[s] if (side is None or r[1]==side) and r[0]>=np.datetime64('2026-08-14T00:00'))
    print('14 Aug-24 Nov 2026 (falling markets): %s = %+.1f R'%(nm,v))
