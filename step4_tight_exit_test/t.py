import numpy as np, pickle, math, collections
B=pickle.load(open('all15.pkl','rb'))
def bars(b,F=60):
    key=(b['t'].astype(np.int64)//F); cut=np.where(np.diff(key)!=0)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    return b['t'][en],b['c'][en],np.maximum.reduceat(b['h'],st),np.minimum.reduceat(b['l'],st),b['sp'][en]
CACHE={}
def run(sym,F=60,N=20,X=10):
    k=(sym,F,N,X)
    if k in CACHE: return CACHE[k]
    t,c,h,l,sp=bars(B[sym],F); pos=0; tr=[]
    mincost=0.0005*np.median(c) if sym.startswith('BTC') else 0.0
    for i in range(N,len(c)):
        hh=h[i-N:i].max(); ll=l[i-N:i].min(); xh=h[i-X:i].max(); xl=l[i-X:i].min()
        if pos==0:
            if c[i]>hh and c[i]>xl: pos=1; ent=c[i]; et=t[i]; cost=max(sp[i],mincost); risk=ent-xl; tight=(h[i]-l[i])/risk
            elif c[i]<ll and c[i]<xh: pos=-1; ent=c[i]; et=t[i]; cost=max(sp[i],mincost); risk=xh-ent; tight=(h[i]-l[i])/risk
        elif pos==1 and c[i]<xl: tr.append(dict(t0=et,t1=t[i],s=sym,d=1,R=(c[i]-ent-cost)/risk,pct=(c[i]-ent-cost)/ent*100,tight=tight,riskpct=risk/ent*100)); pos=0
        elif pos==-1 and c[i]>xh: tr.append(dict(t0=et,t1=t[i],s=sym,d=-1,R=(ent-c[i]-cost)/risk,pct=(ent-c[i]-cost)/ent*100,tight=tight,riskpct=risk/ent*100)); pos=0
    CACHE[k]=tr; return tr
G=['XAUUSD.sd','XAGUSD.sd','BTCUSD.lv','DE40Roll','UK100Roll','JP225Roll','US30Roll','US500Roll','UT100Roll']
O=['EURUSD.sd','GBPUSD.sd','USDJPY.sd','UKOILRoll','USOILRoll']
Y=(2023,2024,2025,2026)
def ts(x): x=np.array(x); return x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>5 and x.std()>0 else 0
def line(name,L):
    if len(L)<20: print('  %-34s too few trades'%name); return
    R=np.array([r['R'] for r in L]); P=np.array([r['pct'] for r in L])
    ys=[sum(r['R'] for r in L if int(str(r['t0'])[:4])==y) for y in Y]
    print('  %-34s n=%5d win%% %2.0f | avg %+.3f R (t%+.1f) | avg %+.3f%% of price | total %+7.1f R | %s'%(name,len(R),100*(R>0).mean(),R.mean(),ts(R),P.mean(),R.sum(),' '.join('%+6.1f'%y for y in ys)))
def split(title,L,th_lo=0.30,th_hi=0.55):
    print(title); line('ALL trades',L); line('TIGHT exit line (>= %.2f)'%th_hi,[r for r in L if r['tight']>=th_hi]); line('middle',[r for r in L if th_lo<=r['tight']<th_hi]); line('WIDE exit line (< %.2f)'%th_lo,[r for r in L if r['tight']<th_lo])
allt=lambda syms,side,**kw:[r for s in syms for r in run(s,**kw) if side==0 or r['d']==side]
print('THE LEAD: trades where the exit line is CLOSE to the entry (tight risk) vs FAR (wide risk).   Columns after total = 2023 2024 2025 2026')
split('\n[1] WHERE IT WAS FOUND — 9 growth markets, BUY side, 1-hour, 20/10',allt(G,1))
print('\n======= DATA THE IDEA HAS NEVER SEEN =======')
split('\n[2] the other 5 markets (currencies + oil), BUY side',allt(O,1))
split('\n[3] SELL side, 9 growth markets',allt(G,-1))
split('\n[4] SELL side, currencies + oil',allt(O,-1))
split('\n[5] different setting 30/15, 9 growth markets, BUY',allt(G,1,N=30,X=15))
split('\n[6] different setting 15/7, 9 growth markets, BUY',allt(G,1,N=15,X=7))
split('\n[7] 4-hour candles 20/10, 9 growth markets, BUY',allt(G,1,F=240))
split('\n[8] 30-minute candles 20/10, 9 growth markets, BUY',allt(G,1,F=30))
split('\n[9] ALL 14 markets, BOTH sides, 1-hour 20/10',allt(G+O,0))
print('\n[10] each of the 14 markets separately (BUY+SELL): avg R tight vs wide')
w=0
for s in G+O:
    L=run(s); a=[r['R'] for r in L if r['tight']>=0.55]; b=[r['R'] for r in L if r['tight']<0.30]
    w+= np.mean(a)>np.mean(b)
    print('    %-10s tight %+.3f (n=%3d) | wide %+.3f (n=%3d) | %s'%(s,np.mean(a),len(a),np.mean(b),len(b),'tight better' if np.mean(a)>np.mean(b) else 'WIDE better'))
print('    tight better in %d of 14 markets'%w)
pickle.dump({'G1':allt(G,1),'ALL':allt(G+O,0)},open('lead.pkl','wb'))
