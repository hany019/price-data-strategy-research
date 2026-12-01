# Ran in the chat on 2026-11-25 04:48 UTC (no file name in the chat).
# What it did: Compute the month-by-month results of the gold rule and what size a monthly "salary" would require
# Exact code as it was run. Only change: local file paths made generic.

import pickle, numpy as np, collections
base=pickle.load(open('gold_base.pkl','rb'))
mo=collections.OrderedDict()
for r in base: mo.setdefault(str(r[0])[:7],0.0); mo[str(r[0])[:7]]+=r[2]
v=np.array(list(mo.values()))
print('months',len(v),'positive',int((v>0).sum()),'avg $%.1f median $%.1f best $%.0f worst $%.0f (on 0.01 lot)'%(v.mean(),np.median(v),v.max(),v.min()))
for y in ('2023','2024','2025','2026'):
    print(y,' '.join('%+5.0f'%x for k,x in mo.items() if k[:4]==y))
# sizing: what size makes avg +$85/month, and what drawdown comes with it
tot=v.sum(); n=len(v); dd=522
for target in (70,85,100):
    k=target/(tot/n); print('to average $%d/month: size %.3f lot -> worst drop $%.0f, worst month $%.0f, biggest single loss $%.0f'%(target,0.01*k,dd*k,v.min()*k,133.5*k))
print('capital so that worst drop = 25%%: per 0.01 lot $%.0f -> avg monthly return %.1f%%'%(dd/0.25,100*(tot/n)/(dd/0.25)))
# consecutive losing months
ls=cur=0
for x in v:
    cur=cur+1 if x<0 else 0; ls=max(ls,cur)
print('longest run of losing months',ls)
