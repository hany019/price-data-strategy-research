import numpy as np, pickle, math, collections
B=pickle.load(open('all15.pkl','rb'))
def bars(b,F):
    key=(b['t'].astype(np.int64)//F); cut=np.where(np.diff(key)!=0)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    return b['t'][en],b['c'][en],np.maximum.reduceat(b['h'],st),np.minimum.reduceat(b['l'],st),b['sp'][en]
def run(sym,F,N,X,costmult=1.0):
    b=B[sym]; t,c,h,l,sp=bars(b,F); pos=0; tr=[]
    mincost=0.0005*np.median(c) if sym.startswith('BTC') else 0.0      # BTC: spread column unusable -> assume 0.05% of price
    for i in range(N,len(c)):
        hh=h[i-N:i].max(); ll=l[i-N:i].min(); xh=h[i-X:i].max(); xl=l[i-X:i].min()
        if pos==0:
            if c[i]>hh and c[i]>xl: pos=1; ent=c[i]; et=t[i]; cost=max(sp[i],mincost)*costmult; risk=ent-xl
            elif c[i]<ll and c[i]<xh: pos=-1; ent=c[i]; et=t[i]; cost=max(sp[i],mincost)*costmult; risk=xh-ent
        elif pos==1 and c[i]<xl: tr.append((et,1,(c[i]-ent-cost)/ent*100,(c[i]-ent-cost)/risk,t[i])); pos=0
        elif pos==-1 and c[i]>xh: tr.append((et,-1,(ent-c[i]-cost)/ent*100,(ent-c[i]-cost)/risk,t[i])); pos=0
    return tr
def tstat(x): x=np.array(x); return x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>5 and x.std()>0 else 0
Y=('2023','2024','2025','2026')
print('SAME RULE ON EVERY MARKET: 1-hour candles, enter on break of 20-hour high/low, exit on break of 10-hour opposite extreme.')
print('R = result in units of the risk taken on that trade (1R = the distance to the exit line at entry).')
print('%-10s %4s %5s | %-17s | %-28s | %-17s %-17s | neighbours positive'%('market','n','win%','avg R (t)','sum R per year 23 24 25 26','longs avg R (t)','shorts avg R (t)'))
ALL={}; rows=[]
for sym in sorted(B):
    tr=run(sym,60,20,10); ALL[sym]=tr
    R=[r[3] for r in tr]; ys=[sum(r[3] for r in tr if str(r[0])[:4]==y) for y in Y]
    L=[r[3] for r in tr if r[1]>0]; S=[r[3] for r in tr if r[1]<0]
    nb=0; nbt=0
    for N,X in ((15,7),(25,12),(30,15),(40,20)):
        for F in (60,):
            q=[r[3] for r in run(sym,F,N,X)]; nbt+=1; nb+= np.sum(q)>0
    q=[r[3] for r in run(sym,240,20,10)]; nbt+=1; nb+= np.sum(q)>0
    allpos=all(y>0 for y in ys if True)
    rows.append((sym,len(R),np.mean(R),tstat(R),ys,allpos,nb,nbt))
    print('%-10s %4d %5.0f | %+.3f (t%+.1f)   | %s = %+6.1f | %+.3f (t%+.1f)    %+.3f (t%+.1f)   | %d of %d %s'%(sym,len(R),100*np.mean(np.array(R)>0),np.mean(R),tstat(R),' '.join('%+6.1f'%y for y in ys),sum(ys),np.mean(L),tstat(L),np.mean(S),tstat(S),nb,nbt,'  <-- every year +' if allpos else ''))
pickle.dump(ALL,open('trend_all.pkl','wb'))
print('\nmarkets positive in total: %d of %d | positive every year: %s'%(sum(1 for r in rows if sum(r[4])>0),len(rows),[r[0] for r in rows if r[5]]))
# portfolio of ALL markets, no selection: sum of R per month
def monthly(syms):
    mo=collections.OrderedDict()
    for s in syms:
        for r in ALL[s]: k=str(r[4])[:7]; mo[k]=mo.get(k,0)+r[3]
    ks=sorted(mo); return ks,np.array([mo[k] for k in ks])
def port(name,syms):
    ks,v=monthly(syms); eq=np.cumsum(v); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ys=[sum(x for k,x in zip(ks,v) if k[:4]==y) for y in Y]
    print('%-34s months %d positive %d | avg %+.2f R/month (t%+.1f) | per year %s | worst month %+.1f R | worst drop %.1f R'%(name,len(v),int((v>0).sum()),v.mean(),tstat(v),' '.join('%+6.1f'%y for y in ys),v.min(),dd))
print('\nPORTFOLIO (sum of R; if each trade risks 1%% of the account, 1R = 1%%):')
port('ALL 14 markets, no selection',sorted(B))
port('gold only',['XAUUSD.sd'])
