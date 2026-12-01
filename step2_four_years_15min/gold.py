import numpy as np, pickle, math
b=pickle.load(open('m15_gold.pkl','rb'))['XAUUSD.sd']
def bars(F):
    key=(b['t'].astype(np.int64)//F); cut=np.where(np.diff(key)!=0)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    return b['t'][en],b['c'][en],np.maximum.reduceat(b['h'],st),np.minimum.reduceat(b['l'],st),b['sp'][en]
def run(F,N,X,costmult=1.0):
    t,c,h,l,sp=bars(F); pos=0; tr=[]
    for i in range(N,len(c)):
        hh=h[i-N:i].max(); ll=l[i-N:i].min(); xh=h[i-X:i].max(); xl=l[i-X:i].min()
        if pos==0:
            if c[i]>hh: pos=1; ent=c[i]; et=t[i]; cost=sp[i]*costmult; ei=i
            elif c[i]<ll: pos=-1; ent=c[i]; et=t[i]; cost=sp[i]*costmult; ei=i
        elif pos==1 and c[i]<xl: tr.append((et,1,c[i]-ent-cost,ent,i-ei)); pos=0
        elif pos==-1 and c[i]>xh: tr.append((et,-1,ent-c[i]-cost,ent,i-ei)); pos=0
    return tr
def desc(tr,label):
    usd=np.array([r[2] for r in tr]); pct=np.array([r[2]/r[3]*100 for r in tr])   # usd = $ per 0.01 lot (1 oz)
    tt=pct.mean()/(pct.std()/math.sqrt(len(pct)))
    eq=np.cumsum(usd); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ys=[sum(r[2]/r[3]*100 for r in tr if str(r[0])[:4]==y) for y in ('2023','2024','2025','2026')]
    return '%-22s n=%3d win%%=%2.0f avg %+.3f%% (t%+.1f) | per year %%: %s | $ on 0.01 lot: total %+6.0f  worst drop %5.0f'%(label,len(tr),100*(usd>0).mean(),pct.mean(),tt,' '.join('%+6.1f'%y for y in ys),usd.sum(),dd)
print('GOLD — trend following on 1-hour candles (enter on break of the N-hour high/low, exit on break of the X-hour opposite extreme)')
base=run(60,20,10); print(desc(base,'N=20 exit=10 (tested)'))
print('\nlong and short separately, by year (sum of % per trade):')
for y in ('2023','2024','2025','2026'):
    L=[r[2]/r[3]*100 for r in base if str(r[0])[:4]==y and r[1]>0]; S=[r[2]/r[3]*100 for r in base if str(r[0])[:4]==y and r[1]<0]
    yy=b['t'].astype('datetime64[Y]').astype(int)+1970==int(y); c=b['c'][yy]
    print('   %s: gold itself %+5.1f%% | longs %+6.1f%% (n=%d) | shorts %+6.1f%% (n=%d)'%(y,100*(c[-1]/c[0]-1),sum(L),len(L),sum(S),len(S)))
print('\nneighbours (is it a lucky single setting or a plateau?):')
for N,X in ((10,5),(15,7),(20,5),(20,10),(20,15),(25,12),(30,15),(40,20),(55,27)):
    print('  '+desc(run(60,N,X),'N=%d exit=%d'%(N,X)))
print('\nother time frames, N=20 exit=10:')
for F,nm in ((15,'M15'),(30,'M30'),(60,'H1'),(120,'H2'),(240,'H4')): print('  '+desc(run(F,20,10),nm))
print('\nif the cost were double (spread x2, for slippage):'); print('  '+desc(run(60,20,10,2.0),'N=20 exit=10'))
u=np.array([r[2] for r in base]); print('\nper trade on 0.01 lot: avg win $%.1f  avg loss $%.1f  biggest loss $%.1f  | trades per week %.1f | avg hold %.0f hours'%(u[u>0].mean(),u[u<0].mean(),u.min(),len(base)/(3.9*52),np.mean([r[4] for r in base])))
# losing streak and drawdown by year
for y in ('2023','2024','2025','2026'):
    uu=np.array([r[2] for r in base if str(r[0])[:4]==y]); eq=np.cumsum(uu); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    print('   %s: $ on 0.01 lot %+6.0f | worst drop $%4.0f | biggest single loss $%4.0f'%(y,uu.sum(),dd,-uu.min()))
# the last 3 months of the data
L=[r for r in base if r[0]>=np.datetime64('2026-08-14T00:00')]; print('14 Aug - 24 Nov 2026: n=%d  $ %+.0f on 0.01 lot'%(len(L),sum(r[2] for r in L)))
pickle.dump(base,open('gold_base.pkl','wb'))
