import numpy as np, pickle, math
B=pickle.load(open('m15_gold.pkl','rb'))
def bars(b,F):
    key=(b['t'].astype(np.int64)//F); cut=np.where(np.diff(key)!=0)[0]
    st=np.r_[0,cut+1]; en=np.r_[cut,len(key)-1]
    h=np.maximum.reduceat(b['h'],st); l=np.minimum.reduceat(b['l'],st)
    return b['t'][en],b['c'][en],h,l,b['sp'][en]
print('A) CLASSIC TREND FOLLOWING (breakout of N-bar high/low, exit at opposite N/2 channel). Profit per trade in % of price after spread; t>2 believable')
print('%-10s %5s %3s | %-26s | long only           short only          | per year (all trades)'%('symbol','frame','N','all trades 2023-2026'))
cnt=0;good=0
for sym in B:
    for F,name in ((60,'H1'),(240,'H4'),(1440,'D1')):
        t,c,h,l,sp=bars(B[sym],F)
        for N in (20,55):
            pos=0; tr=[]; ent=0; et=None
            for i in range(N,len(c)):
                hh=h[i-N:i].max(); ll=l[i-N:i].min(); xh=h[i-N//2:i].max(); xl=l[i-N//2:i].min()
                if pos==0:
                    if c[i]>hh: pos=1; ent=c[i]; et=t[i]; cost=sp[i]
                    elif c[i]<ll: pos=-1; ent=c[i]; et=t[i]; cost=sp[i]
                elif pos==1 and c[i]<xl: tr.append((et,1,(c[i]-ent-cost)/ent*100)); pos=0
                elif pos==-1 and c[i]>xh: tr.append((et,-1,(ent-c[i]-cost)/ent*100)); pos=0
            def s(x):
                x=np.array(x); 
                return '%+6.2f%% (t%+4.1f,n%3d)'%(x.mean(),x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>2 and x.std()>0 else 0,len(x)) if len(x)>=8 else '        -          '
            allx=[r[2] for r in tr]; yrs=[[r[2] for r in tr if str(r[0])[:4]==y] for y in ('2023','2024','2025','2026')]
            cnt+=1; x=np.array(allx); tt=x.mean()/(x.std()/math.sqrt(len(x))) if len(x)>2 else 0
            ok=all(len(y)>=3 and np.mean(y)>0 for y in yrs); good+= (tt>2 and ok)
            print('%-10s %5s %3d | %s sum %+7.1f%% | %s %s | %s'%(sym,name,N,s(allx),sum(allx),s([r[2] for r in tr if r[1]>0]),s([r[2] for r in tr if r[1]<0]),' '.join('%+6.1f'%sum(y) for y in yrs)))
print('trend tests',cnt,'| believable and positive every year:',good)
print('\nfor reference, simply holding 2023->2026: '+' | '.join('%s %+.0f%%'%(s,100*(B[s]['c'][-1]/B[s]['c'][0]-1)) for s in B))

print('\nB) TIME-OF-DAY: average move per hour of the day (server time), in spreads, 4 years. Shown only if same direction in all 4 years and |t|>3')
found=0
for sym in B:
    b=B[sym]; t,c,h,l,sp=bars(b,60)
    ret=np.diff(c); tt=t[1:]; s1=sp[1:]; hr=(tt.astype('datetime64[h]').astype(int)%24); yr=tt.astype('datetime64[Y]').astype(int)+1970
    gap=(np.diff(t).astype(int)<=75)
    med=np.median(sp)
    for H in range(24):
        m=(hr==H)&gap
        if m.sum()<300: continue
        x=ret[m]/med; tstat=x.mean()/(x.std()/math.sqrt(len(x)))
        ys=[ret[m&(yr==y)].mean()/med for y in (2023,2024,2025,2026)]
        if abs(tstat)>3 and (all(v>0 for v in ys) or all(v<0 for v in ys)):
            found+=1; print('   %-10s hour ending %02d:00  avg %+.2f spreads per hour (t%+.1f, n=%d) | by year %s  -> after paying 1 spread: %+.2f'%(sym,H,x.mean(),tstat,len(x),' '.join('%+.2f'%v for v in ys),abs(x.mean())-1))
print('hours found:',found,'of',24*len(B))
