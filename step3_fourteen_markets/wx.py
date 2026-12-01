import numpy as np, pickle, math, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
B=pickle.load(open('all15.pkl','rb'))
def hourly(b):
    key=(b['t'].astype(np.int64)//60); cut=np.where(np.diff(key)!=0)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    return b['t'][en].astype('datetime64[h]'),b['c'][en],np.maximum.reduceat(b['h'],st),np.minimum.reduceat(b['l'],st),b['sp'][en]
H={s:hourly(B[s]) for s in B}
def roll(x,n,f):
    out=np.full(len(x),np.nan)
    for i in range(n-1,len(x)): out[i]=f(x[i-n+1:i+1])
    return out
def feats(s):
    t,c,h,l,sp=H[s]; lc=np.log(c); r=np.r_[0,np.diff(lc)]
    vol24=roll(r,24,np.std); vol168=roll(r,168,np.std); v=np.where(vol24>0,vol24,np.nan)
    F={}
    for k in (1,2,4,8,24,72): F['r%d'%k]=(lc-np.r_[np.full(k,np.nan),lc[:-k]])/(v*math.sqrt(k))
    F['volratio']=vol24/vol168
    for n in (24,120):
        hi=roll(h,n,np.max); lo=roll(l,n,np.min); F['pos%d'%n]=(c-lo)/np.where(hi>lo,hi-lo,np.nan)
    for n in (20,100):
        ma=roll(c,n,np.mean); F['ma%d'%n]=(c-ma)/(c*v*math.sqrt(n))
    F['bar']=(h-l)/np.where(roll(h-l,24,np.mean)>0,roll(h-l,24,np.mean),np.nan)
    hr=(t.astype(int)%24); F['hs']=np.sin(2*np.pi*hr/24); F['hc']=np.cos(2*np.pi*hr/24)
    F['dow']=((t.astype('datetime64[D]').astype(int)+4)%7).astype(float)
    F['sprel']=sp/(c*v)
    return t,c,sp,F
BASE={s:feats(s) for s in B}
CTX=['XAUUSD.sd','US500Roll','EURUSD.sd']
def ctx(s,t):
    out={}
    for p in CTX:
        if p==s: continue
        tp,_,_,Fp=BASE[p]; i=np.searchsorted(tp,t,side='right')-1; ok=(i>=0)&((t-tp[np.clip(i,0,len(tp)-1)]).astype(int)<=3)
        for k in ('r4','r24'):
            a=Fp[k][np.clip(i,0,len(tp)-1)].copy(); a[~ok]=np.nan; out[p[:3]+k]=a
    return out
HOR=4
print('WEATHER-FORECAST TEST: a model reads 20 conditions of the market NOW (recent moves, volatility, position in range, hour, what gold / US stocks / dollar are doing) and forecasts the next %d hours.'%HOR)
print('Learned on 2023-2024 only. Then judged on 2025-2026, which it has never seen. One separate model PER market.')
print('%-10s | model says UP/DOWN with >55%% confidence: how often right | trades n | avg profit per trade after spread (in spreads) | t | all calls accuracy'%'market')
tot=[]; rows=[]
for s in sorted(B):
    t,c,sp,F=BASE[s]; F=dict(F); F.update(ctx(s,t))
    X=np.column_stack([F[k] for k in F]); fut=np.r_[c[HOR:],np.full(HOR,np.nan)]; ret=fut-c
    gapok=np.r_[(t[HOR:]-t[:-HOR]).astype(int)<=HOR*3,np.zeros(HOR,bool)]
    ok=~np.isnan(X).any(axis=1)&~np.isnan(ret)&gapok
    y=(ret>0).astype(int)
    tr=ok&(t<np.datetime64('2025-01-01T00','h')); te=ok&(t>=np.datetime64('2025-01-01T00','h'))
    if tr.sum()<3000 or te.sum()<3000: print('%-10s | not enough history'%s); continue
    m=HistGradientBoostingClassifier(max_iter=150,max_depth=3,learning_rate=0.05,l2_regularization=1.0,random_state=0).fit(X[tr],y[tr])
    p=m.predict_proba(X[te])[:,1]
    sc=StandardScaler().fit(X[tr]); lr=LogisticRegression(C=0.1,max_iter=500).fit(sc.transform(X[tr]),y[tr]); p2=lr.predict_proba(sc.transform(X[te]))[:,1]
    res=[]
    for name,pp in (('boost',p),('linear',p2)):
        idx=np.where(te)[0]; d=np.where(pp>0.55,1,np.where(pp<0.45,-1,0))
        # non-overlapping trades: step HOR
        sel=[]; last=-999
        for j,i in enumerate(idx):
            if d[j]!=0 and i-last>=HOR: sel.append((i,d[j])); last=i
        if len(sel)<30: res.append((name,len(sel),float('nan'),float('nan'),float('nan'),((pp>0.5)==(y[te]==1)).mean())); continue
        pn=np.array([(dd*ret[i]-max(sp[i],1e-12))/max(sp[i],np.median(sp)*0.5) for i,dd in sel]); hit=np.mean([dd*ret[i]>0 for i,dd in sel])
        res.append((name,len(sel),hit,pn.mean(),pn.mean()/(pn.std()/math.sqrt(len(pn))),((pp>0.5)==(y[te]==1)).mean()))
        if name=='boost': tot.append(pn)
    for r in res: print('%-10s | %-6s right %5.1f%% | n %4d | %+6.2f spreads | t%+5.1f | all calls %4.1f%%'%(s,r[0],100*r[2],r[1],r[3],r[4],100*r[5]))
    rows.append((s,res))
allp=np.concatenate(tot); print('\nALL markets together (boost): trades %d | avg %+.2f spreads per trade | t%+.1f'%(len(allp),allp.mean(),allp.mean()/(allp.std()/math.sqrt(len(allp)))))
print('markets where the confident forecast made money on unseen data: boost %d of %d | linear %d of %d'%(sum(1 for s,r in rows if r[0][3]>0),len(rows),sum(1 for s,r in rows if r[1][3]>0),len(rows)))
pickle.dump(rows,open('wx.pkl','wb'))
