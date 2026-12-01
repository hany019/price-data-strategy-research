import numpy as np, glob, os, pickle
U='data/'   # folder with the exported 15-minute CSV files (not included)
PT={'XAUUSD.sd':0.01,'UKOILRoll':0.001,'USOILRoll':0.001,'US30Roll':0.01,'JP225Roll':0.01,'US500Roll':0.01,'EURUSD.sd':0.00001}
B={}
for f in sorted(glob.glob(U+'*_M15_2023*.csv')):
    sym=os.path.basename(f).split('-',1)[1].split('_M15_')[0]
    if sym in B: continue
    t=[];o=[];h=[];l=[];c=[];sp=[]
    with open(f) as fh:
        next(fh)
        for ln in fh:
            a=ln.rstrip('\r\n').split('\t')
            t.append(np.datetime64(a[0].replace('.','-')+'T'+a[1],'m')); o.append(float(a[2])); h.append(float(a[3])); l.append(float(a[4])); c.append(float(a[5])); sp.append(float(a[8])*PT[sym])
    B[sym]=dict(t=np.array(t),o=np.array(o),h=np.array(h),l=np.array(l),c=np.array(c),sp=np.array(sp))
    b=B[sym]; yrs=b['t'].astype('datetime64[Y]').astype(int)+1970
    print('%-10s bars %6d  %s -> %s'%(sym,len(t),t[0],t[-1]))
    for y in sorted(set(yrs)):
        m=yrs==y; r=np.abs(np.diff(np.log(b['c'][m])))
        print('     %d: bars %5d  close %9.2f -> %9.2f  median spread %.4f  median 15m range %.4f  spread/range %.0f%%'%(y,m.sum(),b['c'][m][0],b['c'][m][-1],np.median(b['sp'][m]),np.median((b['h']-b['l'])[m]),100*np.median(b['sp'][m])/max(1e-9,np.median((b['h']-b['l'])[m]))))
pickle.dump(B,open('m15.pkl','wb'))
