import numpy as np, pickle, math, collections
B=pickle.load(open('all15.pkl','rb'))
def bars(b,F):
    key=(b['t'].astype(np.int64)//F); cut=np.where(np.diff(key)!=0)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    return b['t'][en],b['c'][en],np.maximum.reduceat(b['h'],st),np.minimum.reduceat(b['l'],st),b['sp'][en]
def run(sym,tp=None,N=20,X=10,reenter_wait=0):
    b=B[sym]; t,c,h,l,sp=bars(b,60); pos=0; tr=[]; wait=0
    mincost=0.0005*np.median(c) if sym.startswith('BTC') else 0.0
    for i in range(N,len(c)):
        hh=h[i-N:i].max(); xl=l[i-X:i].min()
        if pos==0:
            if c[i]>hh and c[i]>xl: pos=1; ent=c[i]; et=t[i]; cost=max(sp[i],mincost); risk=ent-xl; ei=i
        else:
            if tp is not None and h[i]>=ent+tp*risk: tr.append((et,1,0,(tp*risk-cost)/risk,t[i],i-ei)); pos=0
            elif c[i]<xl: tr.append((et,1,0,(c[i]-ent-cost)/risk,t[i],i-ei)); pos=0
    return tr
G=['XAUUSD.sd','XAGUSD.sd','BTCUSD.lv','DE40Roll','UK100Roll','JP225Roll','US30Roll','US500Roll','UT100Roll']
Y=('2023','2024','2025','2026')
def ts(x): x=np.array(x); return x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>5 and x.std()>0 else 0
print('BUY-ONLY trend entries on the 9 growth markets. Same entries; only the EXIT changes: "take the profit and go" at a fixed target, or let it run.')
print('%-28s %6s %5s %8s %8s | %-28s | months+ | worst drop | avg hold h'%('exit','trades','win%','avg R','total R','2023   2024   2025   2026'))
for tp in (0.25,0.5,1,1.5,2,3,5,None):
    R=[];mo=collections.defaultdict(float);hold=[]
    for s in G:
        for r in run(s,tp): R.append(r[3]); mo[str(r[4])[:7]]+=r[3]; hold.append(r[5])
    ks=sorted(mo); v=np.array([mo[k] for k in ks]); eq=np.cumsum(v); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ys=[sum(x for k,x in zip(ks,v) if k[:4]==y) for y in Y]
    print('%-28s %6d %5.0f %+8.3f %+8.1f | %s | %2d/%d   | %6.0f     | %5.1f'%('take profit at %.2f R'%tp if tp else 'no target (let it run)',len(R),100*np.mean(np.array(R)>0),np.mean(R),sum(R),' '.join('%+6.1f'%y for y in ys),int((v>0).sum()),len(v),dd,np.mean(hold)))
# where does the money come from when it runs?
R=sorted([r[3] for s in G for r in run(s,None)],reverse=True); tot=sum(R)
print('\nwith no target: %d trades, total %+.1f R. Best 5%% of trades (%d) made %+.1f R; the other 95%% made %+.1f R'%(len(R),tot,len(R)//20,sum(R[:len(R)//20]),sum(R[len(R)//20:])))
print('share of trades that ever reached +1R: computed via TP1 win rate above; trades bigger than +3R: %d (%.1f%%), +5R: %d'%(sum(x>=3 for x in R),100*np.mean(np.array(R)>=3),sum(x>=5 for x in R)))
# gold alone
print('\ngold alone:')
for tp in (0.5,1,2,None):
    R=[r[3] for r in run('XAUUSD.sd',tp)]; print('   %-24s trades %4d win%% %2.0f avg %+.3f total %+6.1f'%('take profit at %.1f R'%tp if tp else 'let it run',len(R),100*np.mean(np.array(R)>0),np.mean(R),sum(R)))
