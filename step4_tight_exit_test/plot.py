import numpy as np, pickle
exec(open('t.py').read().split("print('THE LEAD")[0])
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
SURF='#fcfcfb'; INK='#0b0b0b'; INK2='#52514e'; GRID='#e6e5e0'; BLUE='#2a78d6'; ORANGE='#eb6834'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2})
def curve(L):
    L=sorted(L,key=lambda r:r['t1']); return [r['t1'].astype('datetime64[s]').astype(object) for r in L], np.cumsum([r['R'] for r in L])
found=allt(G,1); unseen=allt(O,1)+allt(G,-1)+allt(O,-1)
fig,axs=plt.subplots(2,1,figsize=(7.2,8.6),dpi=200,sharex=True); fig.patch.set_facecolor(SURF)
for ax,L,title in ((axs[0],found,'Where the idea was found: BUY side, 9 growth markets'),(axs[1],unseen,'Data the idea never saw: other 5 markets, and every SELL trade')):
    ax.set_facecolor(SURF)
    T=[r for r in L if r['tight']>=0.55]; W=[r for r in L if r['tight']<0.30]
    x,y=curve(T); ax.plot(x,y,color=BLUE,lw=2,label='Exit line CLOSE to entry (tight risk)')
    ax.annotate('%+.0f R  (%d trades)'%(y[-1],len(T)),(x[-1],y[-1]),xytext=(6,0),textcoords='offset points',va='center',fontsize=9.5,fontweight='bold',color=INK)
    x2,y2=curve(W); ax.plot(x2,y2,color=ORANGE,lw=2,label='Exit line FAR from entry (wide risk)')
    off=-10 if abs(y2[-1]-y[-1])<25 and y2[-1]<y[-1] else (10 if abs(y2[-1]-y[-1])<25 else 0)
    ax.annotate('%+.0f R  (%d trades)'%(y2[-1],len(W)),(x2[-1],y2[-1]),xytext=(6,off),textcoords='offset points',va='center',fontsize=9.5,fontweight='bold',color=INK)
    ax.axhline(0,color=INK2,lw=0.8)
    ax.set_title(title,loc='left',fontsize=11,fontweight='bold',pad=8)
    ax.grid(axis='y',color=GRID,lw=0.8); ax.set_axisbelow(True)
    for s in ('top','right','left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(GRID); ax.tick_params(length=0); ax.set_ylabel('Cumulative result, in R')
axs[0].legend(loc='upper left',frameon=False,fontsize=9.5)
axs[1].xaxis.set_major_locator(mdates.YearLocator()); axs[1].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.suptitle('Does a tight exit line pick better trades?  4 years, 14 markets',x=0.02,y=0.985,ha='left',fontsize=13,fontweight='bold')
fig.text(0.02,0.955,'Trend rule on 1-hour candles (break of 20-hour high/low, exit at 10-hour opposite extreme).\n1 R = the amount risked on one trade.',ha='left',va='top',fontsize=8.5,color=INK2)
fig.subplots_adjust(left=0.12,right=0.72,top=0.885,bottom=0.05,hspace=0.18)
fig.savefig('tight_exit_test_4years.png',facecolor=SURF)
T=[r for r in unseen if r['tight']>=0.55]; W=[r for r in unseen if r['tight']<0.30]
print('unseen: tight n=%d avg %+.3f total %+.1f | wide n=%d avg %+.3f total %+.1f'%(len(T),np.mean([r['R'] for r in T]),sum(r['R'] for r in T),len(W),np.mean([r['R'] for r in W]),sum(r['R'] for r in W)))
