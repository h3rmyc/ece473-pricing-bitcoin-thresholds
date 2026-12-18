exec(open(__import__('pathlib').Path(__file__).with_name('figures_results.py')).read().split('# ---- Fig1')[0])
import matplotlib.pyplot as plt
def X(t):return (t['S']-t['K'])/(t['hi']-t['lo'])*2
def mis(t):return (t['S']>t['K'])!=(t['yes']==1)
def draw(split,fn):
    fig,axs=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
    for ax,(name,T) in zip(axs,(('BTC',BTC),('ETH',ETH))):
        if not split:
            ax.scatter([X(t) for t in T],[t['settle'] for t in T],marker='o',s=36,facecolor='#777777',edgecolor='black',linewidth=.7,zorder=3,label='All trades')
        else:
            for lad,mk,fc,lab in(('early','o','black','Early ladder (08:00 UTC, aligned)'),('late','^','white','Late ladder (5 p.m. ET)')):
                L=[t for t in T if t['ladder']==lad]
                ax.scatter([X(t) for t in L],[t['settle'] for t in L],marker=mk,s=38,facecolor=fc,edgecolor='black',linewidth=.8,zorder=3,label=lab)
            M=[t for t in T if mis(t)]
            ax.scatter([X(t) for t in M],[t['settle'] for t in M],marker='o',s=210,facecolor='none',edgecolor='black',linewidth=1.1,zorder=4,label='Kalshi and Deribit settle on opposite sides')
        ax.plot([-1.5,-1,-1e-9,1e-9,1,1.5],[0,0,-100,100,0,0],color='#888',lw=1,ls='--',zorder=1)
        ax.axhline(0,color='black',lw=.7);ax.axvline(0,color='#bbbbbb',lw=.7);ax.set_xlim(-1.6,2.6);ax.set_ylim(-225,125)
        ax.set_title(name,loc='left',fontsize=11.5);grid(ax,'both');ax.yaxis.set_major_formatter(usd)
        ax.set_xlabel('Delivery price minus threshold, in half-spread widths')
    axs[0].set_ylabel('Settlement flow per trade');axs[0].legend(frameon=False,loc='lower left',fontsize=9,borderaxespad=.3)
    fig.tight_layout();fig.savefig(OUT/f'{fn}.png',dpi=300);fig.savefig(OUT/f'{fn}.pdf');plt.close()
draw(False,'fig6a_settlement_pooled');draw(True,'fig6b_settlement_split')
