import numpy as np, pickle, math
B=pickle.load(open('m15_gold.pkl','rb'))
def resample(b,F):
    if F==15: return b['t'],b['c'],b['sp']
    key=(b['t'].astype(np.int64)//F); idx=np.r_[np.where(np.diff(key)!=0)[0],len(key)-1]
    return b['t'][idx],b['c'][idx],b['sp'][idx]
def roll(c,N):
    cs=np.cumsum(np.r_[0,c]); cs2=np.cumsum(np.r_[0,c*c])
    m=(cs[N:]-cs[:-N])/N; v=(cs2[N:]-cs2[:-N])/N-m*m
    return m,np.sqrt(np.maximum(v,0))
DISC=np.datetime64('2026-08-14T00:00')
def run(sym,F,N,Z,H,follow=True):
    t,c,sp=resample(B[sym],F); m,s=roll(c,N); c2=c[N-1:]; t2=t[N-1:]; sp2=sp[N-1:]
    z=(c2-m)/np.where(s>0,s,np.nan)
    medsp=np.nanmedian(sp2)
    out=[]; i=0; n=len(z)
    while i<n-H:
        if not np.isnan(z[i]) and abs(z[i])>=Z:
            if (t2[i+H]-t2[i]).astype(int)<=3*H*F:
                d=np.sign(z[i]) if follow else -np.sign(z[i])
                cost=max(sp2[i],medsp*0.5)
                out.append((t2[i],d,(d*(c2[i+H]-c2[i])-cost)/cost,(d*(c2[i+H]-c2[i])-cost)/c2[i]*100))
            i+=H
        else: i+=1
    return out
def summ(tr,mask=None):
    x=np.array([r[2] for r in tr]) if mask is None else np.array([r[2] for r in tr if mask(r)])
    if len(x)<20: return None
    return x.mean(), x.mean()/(x.std()/math.sqrt(len(x))), len(x)
yr=lambda r: int(str(r[0])[:4])
print('PRE-REGISTERED TEST: the exact "go with the move" rules found on Aug-Nov 2026, now on data they have never seen (Jan 2023 -> 13 Aug 2026).')
print('Numbers = average profit per trade, in spreads, AFTER paying the spread. t>2 = believable.')
print('%-10s %3s %2s %3s %3s | %-22s | %-18s %-18s %-18s %-18s | %s'%('symbol','F','N','Z','H','UNSEEN 2023->Aug26','2023','2024','2025','2026 to Aug','discovery Aug-Nov26'))
res=[]
for sym in B:
    for F in (15,60):
        for N in (20,50):
            for Z in (2.0,2.5):
                for H in (max(1,N//4),N):
                    tr=run(sym,F,N,Z,H,True)
                    oos=summ(tr,lambda r:r[0]<DISC); dis=summ(tr,lambda r:r[0]>=DISC)
                    ys=[summ(tr,lambda r,y=y:r[0]<DISC and yr(r)==y) for y in (2023,2024,2025,2026)]
                    if not oos: continue
                    res.append((sym,F,N,Z,H,oos,ys,dis))
                    f=lambda s:'%+6.2f (t%+4.1f,n%4d)'%s if s else '        -         '
                    print('%-10s %3d %2d %.1f %3d | %s   | %s %s %s %s | %s'%(sym,F,N,Z,H,f(oos),f(ys[0]),f(ys[1]),f(ys[2]),f(ys[3]),f(dis)))
pos=[r for r in res if r[5][0]>0]; sig=[r for r in res if r[5][1]>2]
ally=[r for r in res if all(y and y[0]>0 for y in r[6])]
print('\ntests',len(res),'| profitable on unseen data:',len(pos),'| believable (t>2):',len(sig),'| profitable in ALL four years:',len(ally))
for r in ally: print('   all-years:',r[:5],'oos %+.2f t%+.1f n%d'%r[5])
# fade side for comparison
resf=[]
for sym in B:
    for F in (15,60):
        for N in (20,50):
            for Z in (2.0,2.5):
                for H in (max(1,N//4),N):
                    tr=run(sym,F,N,Z,H,False); oos=summ(tr,lambda r:r[0]<DISC)
                    ys=[summ(tr,lambda r,y=y:r[0]<DISC and yr(r)==y) for y in (2023,2024,2025,2026)]
                    if oos: resf.append((sym,F,N,Z,H,oos,ys))
print('FADE (return to average): profitable on unseen data: %d of %d | t>2: %d | all four years: %d'%(sum(1 for r in resf if r[5][0]>0),len(resf),sum(1 for r in resf if r[5][1]>2),sum(1 for r in resf if all(y and y[0]>0 for y in r[6]))))
for r in resf:
    if all(y and y[0]>0 for y in r[6]): print('   fade all-years:',r[:5],'oos %+.2f t%+.1f n%d'%r[5],' years:',' '.join('%+.2f'%y[0] for y in r[6]))
pickle.dump((res,resf),open('oos_gold.pkl','wb'))
