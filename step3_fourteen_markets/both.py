import numpy as np, pickle, math, collections, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
B=pickle.load(open('all15.pkl','rb'))
def bars(b,F=60):
    key=(b['t'].astype(np.int64)//F); cut=np.where(np.diff(key)!=0)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    return b['t'][en],b['c'][en],np.maximum.reduceat(b['h'],st),np.minimum.reduceat(b['l'],st),b['sp'][en]
G=['XAUUSD.sd','XAGUSD.sd','BTCUSD.lv','DE40Roll','UK100Roll','JP225Roll','US30Roll','US500Roll','UT100Roll']
HB={s:bars(B[s]) for s in G}
def run(sym,mode='run',N=20,X=10,par=None):
    t,c,h,l,sp=HB[sym]; pos=0; tr=[]
    mincost=0.0005*np.median(c) if sym.startswith('BTC') else 0.0
    for i in range(N,len(c)):
        hh=h[i-N:i].max(); xl=l[i-X:i].min()
        if pos==0:
            if c[i]>hh and c[i]>xl:
                pos=1; ent=c[i]; et=t[i]; cost=max(sp[i],mincost); risk=ent-xl; ei=i; half=False; be=False; banked=0.0
                feat=[(c[i]-hh)/risk, risk/ent*100, (c[i]/c[i-72]-1)*100/(risk/ent*100) if i>=72 else 0, (c[i]-l[i-120:i].min())/max(1e-9,h[i-120:i].max()-l[i-120:i].min()) if i>=120 else 0.5,
                      int(str(t[i])[11:13]), np.std(np.diff(np.log(c[i-24:i+1])))/max(1e-12,np.std(np.diff(np.log(c[max(0,i-168):i+1])))), G.index(sym), (h[i]-l[i])/risk]
        else:
            cur=(c[i]-ent)/risk; hi=(h[i]-ent)/risk
            if mode=='half' and not half and hi>=par: half=True; banked=0.5*par
            if mode=='be' and not be and hi>=par: be=True
            out=None
            if mode=='tp' and hi>=par: out=par
            elif mode=='time' and i-ei>=par[0] and cur<par[1]: out=cur
            elif mode=='be' and be and l[i]<=ent: out=0.0
            elif c[i]<xl: out=cur
            if out is not None:
                if mode=='half' and half: res=banked+0.5*out
                else: res=out
                tr.append((et,sym,res-cost/risk,t[i],feat,i-ei)); pos=0
    return tr
Y=('2023','2024','2025','2026')
def show(name,TR):
    R=np.array([r[2] for r in TR]); mo=collections.defaultdict(float)
    for r in TR: mo[str(r[3])[:7]]+=r[2]
    ks=sorted(mo); v=np.array([mo[k] for k in ks]); eq=np.cumsum(v); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ys=[sum(x for k,x in zip(ks,v) if k[:4]==y) for y in Y]
    print('%-46s trades %5d win%% %2.0f total %+7.1f | %s | months+ %2d/%d | worst drop %3.0f'%(name,len(R),100*(R>0).mean(),R.sum(),' '.join('%+6.1f'%y for y in ys),int((v>0).sum()),len(v),dd))
allrun=[r for s in G for r in run(s,'run')]
print('MACHINES THAT TRY TO DO BOTH (buy-only, 9 growth markets, same entries)')
show('A) let it run (reference)',allrun)
show('B) snatch everything at +1R (reference)',[r for s in G for r in run(s,'tp',par=1.0)])
for k in (0.5,1.0,2.0): show('C) close HALF at +%.1fR, let half run'%k,[r for s in G for r in run(s,'half',par=k)])
for k in (1.0,2.0): show('D) after +%.1fR, never let it become a loss'%k,[r for s in G for r in run(s,'be',par=k)])
for hrs,th in ((6,0.0),(12,0.0),(12,0.5),(24,0.5),(24,1.0)): show('E) quit after %dh if not yet +%.1fR'%(hrs,th),[r for s in G for r in run(s,'time',par=(hrs,th))])
# F) the smart machine: predict at entry which trades will run
X=np.array([r[4] for r in allrun]); y=(np.array([r[2] for r in allrun])>=2.0).astype(int); tt=np.array([r[0] for r in allrun])
tr=tt<np.datetime64('2025-01-01T00:00'); te=~tr
m=HistGradientBoostingClassifier(max_iter=120,max_depth=3,learning_rate=0.05,l2_regularization=1.0,random_state=0).fit(X[tr],y[tr])
p=m.predict_proba(X[te])[:,1]
print('\nF) SMART MACHINE: learns on 2023-24 to recognise AT ENTRY the trades that will run (>= +2R), then is judged on 2025-26')
print('   big runners in 2025-26: %d of %d trades (%.1f%%). Quality of its guess (0.50 = coin flip, 1.00 = perfect): %.3f'%(y[te].sum(),te.sum(),100*y[te].mean(),roc_auc_score(y[te],p)))
tp1={ (r[0],r[1]):r[2] for s in G for r in run(s,'tp',par=1.0)}
te_idx=np.where(te)[0]; runR=np.array([allrun[i][2] for i in te_idx])
thr=np.quantile(p,0.5)
# machine: predicted runner -> let run ; else -> snatch at 1R. Approximate snatch result per same entry: min(actual path TP1) = if trade ever reached +1R (unknown here) -> use TP1 run matched by entry time & symbol
snR=np.array([tp1.get((allrun[i][0],allrun[i][1]),allrun[i][2]) for i in te_idx])
mach=np.where(p>=thr,runR,snR)
print('   on 2025-26:  let everything run %+.1f R | snatch everything at 1R %+.1f R | SMART MACHINE (run the half it likes, snatch the rest) %+.1f R'%(runR.sum(),snR.sum(),mach.sum()))
top=p>=np.quantile(p,0.8); print('   the 20%% of trades it liked MOST: avg %+.3f R ; the 80%% it liked less: avg %+.3f R ; all: %+.3f R'%(runR[top].mean(),runR[~top].mean(),runR.mean()))
