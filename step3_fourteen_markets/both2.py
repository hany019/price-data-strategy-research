import numpy as np, pickle, math, collections, warnings
warnings.filterwarnings('ignore')
exec(open('both.py').read().split("Y=('2023'")[0])
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
allrun=[r for s in G for r in run(s,'run')]
X=np.array([r[4] for r in allrun]); R=np.array([r[2] for r in allrun]); tt=np.array([r[0] for r in allrun]); yr=np.array([int(str(t)[:4]) for t in tt]); sym=np.array([r[1] for r in allrun])
names=['breakout size / risk','risk as % of price','prior 72h move / risk','position in 5-day range','hour','vol now / vol week','market','entry bar size / risk']
def ts(x): return x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>5 and x.std()>0 else 0
print('WALK-FORWARD: each year the machine is trained only on the years before it, then picks trades in that year')
tot_top=[];tot_rest=[]
for Yt in (2024,2025,2026):
    tr=yr<Yt; te=yr==Yt
    m=HistGradientBoostingClassifier(max_iter=120,max_depth=3,learning_rate=0.05,l2_regularization=1.0,random_state=0).fit(X[tr],(R[tr]>=2).astype(int))
    p=m.predict_proba(X[te])[:,1]; q=np.quantile(p,[0.5,0.8])
    top=p>=q[1]; mid=(p>=q[0])&~top; low=p<q[0]
    print('  %d: guess quality %.3f | top 20%%: n=%3d avg %+.3f R total %+6.1f | middle 30%%: avg %+.3f total %+6.1f | bottom 50%%: avg %+.3f total %+6.1f | all: %+6.1f'%(Yt,roc_auc_score((R[te]>=2).astype(int),p),top.sum(),R[te][top].mean(),R[te][top].sum(),R[te][mid].mean(),R[te][mid].sum(),R[te][low].mean(),R[te][low].sum(),R[te].sum()))
    tot_top+=list(R[te][top]); tot_rest+=list(R[te][~top])
a=np.array(tot_top); b=np.array(tot_rest); print('  2024-26 together: top 20%% n=%d avg %+.3f (t%+.1f) total %+.1f | the other 80%% n=%d avg %+.3f (t%+.1f) total %+.1f'%(len(a),a.mean(),ts(a),a.sum(),len(b),b.mean(),ts(b),b.sum()))
print('\nWHICH SINGLE CONDITION SEPARATES THEM? trades sorted into 5 equal groups by each condition (avg R per trade; and by year for lowest and highest group)')
for j,nm in enumerate(names):
    if nm in('market','hour'): continue
    q=np.quantile(X[:,j],[0.2,0.4,0.6,0.8]); g=np.digitize(X[:,j],q)
    line=' '.join('%+.3f'%R[g==k].mean() for k in range(5))
    lo=' '.join('%+.2f'%R[(g==0)&(yr==y)].mean() for y in (2023,2024,2025,2026)); hi=' '.join('%+.2f'%R[(g==4)&(yr==y)].mean() for y in (2023,2024,2025,2026))
    print('  %-26s low->high: %s | lowest group by year: %s | highest group by year: %s | cut points %s'%(nm,line,lo,hi,' '.join('%.2f'%x for x in q)))
print('\nby market, all trades avg R:',' '.join('%s %+.3f'%(s[:5],R[sym==s].mean()) for s in G))
