import numpy as np, glob, os, pickle
U='data/'   # folder with the exported 15-minute CSV files (not included)
B={}
for f in sorted(glob.glob(U+'*_M15_2023*.csv')):
    sym=os.path.basename(f).split('-',1)[1].split('_M15_')[0]
    if sym in B: continue
    t=[];o=[];h=[];l=[];c=[];sp=[]; dec=0
    with open(f) as fh:
        next(fh)
        for k,ln in enumerate(fh):
            a=ln.rstrip('\r\n').split('\t')
            if k<200 and '.' in a[5]: dec=max(dec,len(a[5].split('.')[1]))
            t.append(np.datetime64(a[0].replace('.','-')+'T'+a[1],'m')); o.append(float(a[2])); h.append(float(a[3])); l.append(float(a[4])); c.append(float(a[5])); sp.append(float(a[8]))
    pt=10.0**(-dec)
    B[sym]=dict(t=np.array(t),o=np.array(o),h=np.array(h),l=np.array(l),c=np.array(c),sp=np.array(sp)*pt)
    b=B[sym]; print('%-10s bars %6d %s -> %s | digits %d | close %10.3f -> %10.3f (%+.0f%%) | median spread %.5f = %.3f%% of price | spread/15m-range %.0f%%'%(sym,len(t),t[0],t[-1],dec,c[0],c[-1],100*(c[-1]/c[0]-1),np.median(b['sp']),100*np.median(b['sp'])/np.median(b['c']),100*np.median(b['sp'])/np.median(b['h']-b['l'])))
pickle.dump(B,open('all15.pkl','wb'))
