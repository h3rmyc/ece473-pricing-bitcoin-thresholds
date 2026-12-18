import json,statistics as st,datetime,math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from config import DERIVED,OUT
BTC=json.load(open(DERIVED/'trades_btc.json')); ETH=json.load(open(DERIVED/'trades_eth.json'))
B1,B2,INK,SUB,GRID='#1b1b1b','#8a8a8a','#000000','#000000','#dddddd'
plt.rcParams.update({'font.family':['Liberation Serif','Times New Roman','DejaVu Serif'],'mathtext.fontset':'stix','font.size':11,'axes.edgecolor':'#000000','axes.linewidth':.8,'hatch.linewidth':.8,'axes.labelsize':11.5,'xtick.labelsize':10.5,'ytick.labelsize':10.5,'legend.fontsize':10.5,'savefig.bbox':'tight','axes.labelcolor':SUB,'xtick.color':SUB,'ytick.color':SUB,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white'})
def grid(ax,axis='y'):ax.grid(axis=axis,color=GRID,lw=.5,ls=':');ax.set_axisbelow(True)
usd=FuncFormatter(lambda v,_:f'${v:,.0f}' if v>=0 else f'-${abs(v):,.0f}')
def m(T,k):return st.mean(t[k] for t in T)
# ---- Fig1 waterfall
def steps(T):
    g=m(T,'gross');fk=m(T,'fk');fd=m(T,'fd');se=m(T,'settle');dl=m(T,'delfee')
    return [('Gross\nentry edge',g),('Entry\nfees',-(fk+fd)),('Settlement\nflows',se),('Delivery fee\n+ $1',-(dl+1))]
fig,axs=plt.subplots(1,2,figsize=(10,3.8),sharey=True)
for ax,(name,T,c) in zip(axs,(('BTC, 97 trades',BTC,B1),('ETH, 56 trades',ETH,B2))):
    s=steps(T);run=0;x=0
    for lab,v in s:
        lo=min(run,run+v);ax.bar(x,abs(v),bottom=lo,width=.62,color=c if v>0 else 'white',edgecolor='black',linewidth=.8,hatch=None if v>0 else '////')
        ax.text(x,(run+v if v>0 else run+v)+(2.2 if v>0 else -2.2),f'{v:+.1f}',ha='center',va='bottom' if v>0 else 'top',fontsize=10.5,color=INK)
        run+=v;x+=1
    ax.bar(x,abs(run),bottom=min(0,run),width=.62,color='white',edgecolor='black',linewidth=1.2,hatch='xxxx');ax.text(x,run-2.2,f'{run:+.1f}',ha='center',va='top',fontsize=10.5,color=INK,fontweight='bold')
    ax.axhline(0,color='#888',lw=.8);ax.set_xticks(range(len(s)+1));ax.set_xticklabels([a for a,_ in s]+['Net P&L\nper trade'],fontsize=10)
    ax.set_title(name,loc='left',color=INK,fontsize=11.5);grid(ax);ax.yaxis.set_major_formatter(usd)
axs[0].set_ylabel('Average dollars per trade');axs[0].set_ylim(-75,40)
fig.tight_layout(rect=(0,0,1,1));fig.savefig(OUT/'fig1_cost_waterfall.png',dpi=300);fig.savefig(OUT/'fig1_cost_waterfall.pdf');plt.close()
# ---- Fig2 cumulative
import matplotlib.dates as md
fig,axs=plt.subplots(2,1,figsize=(7.2,5.2),sharex=True,sharey=True)
for ax,(T,c,lab) in zip(axs,((BTC,B1,'BTC'),(ETH,B2,'ETH'))):
    T2=sorted(T,key=lambda t:t['date']);cum=0;xs=[];ys=[]
    for t in T2:cum+=t['pnl'];xs.append(datetime.date.fromisoformat(t['date']));ys.append(cum)
    ax.fill_between(xs,ys,0,step='post',color='#e4e4e4',lw=0)
    ax.step(xs,ys,where='post',color='black',lw=1.1)
    ax.plot(xs,ys,'o',color='black',ms=2.6,mfc='white',mew=.7)
    ax.axhline(0,color='black',lw=.7);ax.set_ylabel('Cumulative P&L')
    ax.text(.01,.06,f'{lab}: {len(T)} trades, ends at -${abs(ys[-1]):,.0f}',transform=ax.transAxes,fontsize=11,va='bottom')
    ax.yaxis.set_major_formatter(usd);ax.set_ylim(-2150,250);grid(ax)
axs[1].xaxis.set_major_formatter(md.DateFormatter('%b %Y'));axs[1].xaxis.set_major_locator(md.MonthLocator(interval=2))
fig.tight_layout();fig.savefig(OUT/'fig2_cumulative_pnl.png',dpi=300);fig.savefig(OUT/'fig2_cumulative_pnl.pdf');plt.close()
# ---- Fig3 settlement by outcome
fig,axs=plt.subplots(1,2,figsize=(8,3.6),sharey=True)
for ax,(name,T,c) in zip(axs,(('BTC',BTC,B1),('ETH',ETH,B2))):
    for i,(lab,y) in enumerate((('Kalshi resolved\nNo',0),('Kalshi resolved\nYes',1))):
        v=[t['settle'] for t in T if t['yes']==y];mu=st.mean(v)
        ax.bar(i,mu,width=.55,color=c,edgecolor='black',linewidth=.6);ax.text(i,mu+(-6 if mu<0 else 6),f'{mu:+.0f}\n(n={len(v)})',ha='center',va='top' if mu<0 else 'bottom',fontsize=10.5,color=INK)
    ax.axhline(0,color='#888',lw=.8);ax.set_xticks([0,1]);ax.set_xticklabels(['Kalshi resolved\nNo','Kalshi resolved\nYes'],fontsize=10);ax.set_title(name,loc='left',color=INK,fontsize=11.5);grid(ax);ax.yaxis.set_major_formatter(usd)
axs[0].set_ylabel('Average settlement flow per trade');axs[0].set_ylim(-175,50)
fig.tight_layout(rect=(0,0,1,1));fig.savefig(OUT/'fig3_settlement_by_outcome.png',dpi=300);fig.savefig(OUT/'fig3_settlement_by_outcome.pdf');plt.close()
# ---- Fig4 edge vs pnl
fig,ax=plt.subplots(figsize=(6.4,4.2))
for T,c,lab in ((BTC,B1,'BTC'),(ETH,B2,'ETH')):
    ax.scatter([t['edge'] for t in T],[t['pnl'] for t in T],marker='o' if lab=='BTC' else '^',s=34,color=c,alpha=.75,edgecolor='black',linewidth=.6,label=lab)
xs=[t['edge'] for t in BTC+ETH];mx=max(xs)
ax.plot([0,mx],[0,mx],color='#888',lw=1,ls='--');ax.text(mx,-232,'Dashed line: P&L equals apparent edge',fontsize=10.5,color=INK,ha='right')
ax.axhline(0,color='#888',lw=.8);grid(ax,'both');ax.xaxis.set_major_formatter(usd);ax.yaxis.set_major_formatter(usd)
ax.set_ylim(-245,140);ax.set_xlabel('Apparent net entry edge at signal (per trade)');ax.set_ylabel('Realized P&L (per trade)');ax.legend(frameon=False,loc='upper right')
pass
fig.tight_layout();fig.savefig(OUT/'fig4_edge_vs_pnl.png',dpi=300);fig.savefig(OUT/'fig4_edge_vs_pnl.pdf');plt.close()
# ---- Fig5 Sharpe
rows=[('BTC','Strategy (97 trades)',-2.97,-4.64,-0.98,B1),('BTC','Buy and hold, Feb-Dec',-1.30,-3.39,0.85,'#b5b5b5'),('ETH','Strategy (56 trades)',-3.10,-4.51,-1.36,B2),('ETH','Buy and hold, Feb-Dec',-0.98,-3.12,1.06,'#b5b5b5')]
fig,ax=plt.subplots(figsize=(7.2,3.6));ys=[-0.2,0.8,2,3][::-1]
for y,(a,lab,v,lo,hi,c) in zip(ys,rows):
    ax.plot([lo,hi],[y,y],color='black',lw=1.0);ax.plot([lo,lo],[y-.12,y+.12],color='black',lw=1.0);ax.plot([hi,hi],[y-.12,y+.12],color='black',lw=1.0);ax.scatter([v],[y],s=60,color=c,zorder=3,edgecolor='black',linewidth=.6);ax.text(hi+.12,y,f'{v:.2f}  [{lo:.1f}, {hi:.1f}]',va='center',fontsize=10.5,color=INK,bbox=dict(fc='white',ec='none',pad=1.5),zorder=4)
ax.set_yticks(ys);ax.set_yticklabels([f'{a}: {l}' for a,l,*_ in rows],fontsize=10.5);ax.axvline(0,color='#888',lw=.8);grid(ax,'x')
ax.set_xlim(-5.5,4);ax.set_xlabel('Annualized Sharpe ratio (0% risk-free, daily, bootstrap 95% interval)');pass
pass
fig.tight_layout();fig.savefig(OUT/'fig5_sharpe_vs_buyhold.png',dpi=300);fig.savefig(OUT/'fig5_sharpe_vs_buyhold.pdf');plt.close()
print('ok')
