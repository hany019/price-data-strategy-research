# Ran in the chat on 2026-11-24 18:16 UTC (no file name in the chat).
# What it did: Run the same four-year tests on the gold file
# Exact code as it was run. Only change: local file paths made generic.

import numpy as np, pickle
f='data/XAUUSD.sd_M15_202301030100_202611241700.csv'
t=[];o=[];h=[];l=[];c=[];sp=[]
with open(f) as fh:
    next(fh)
    for ln in fh:
        a=ln.rstrip('\r\n').split('\t')
        t.append(np.datetime64(a[0].replace('.','-')+'T'+a[1],'m')); o.append(float(a[2])); h.append(float(a[3])); l.append(float(a[4])); c.append(float(a[5])); sp.append(float(a[8])*0.01)
b=dict(t=np.array(t),o=np.array(o),h=np.array(h),l=np.array(l),c=np.array(c),sp=np.array(sp))
yrs=b['t'].astype('datetime64[Y]').astype(int)+1970
print('XAUUSD.sd bars',len(t),t[0],'->',t[-1])
for y in sorted(set(yrs)):
    m=yrs==y; print('   %d: bars %5d close %8.2f -> %8.2f median spread %.2f median 15m range %.2f spread/range %.0f%%'%(y,m.sum(),b['c'][m][0],b['c'][m][-1],np.median(b['sp'][m]),np.median((b['h']-b['l'])[m]),100*np.median(b['sp'][m])/np.median((b['h']-b['l'])[m])))
pickle.dump({'XAUUSD.sd':b},open('m15_gold.pkl','wb'))
