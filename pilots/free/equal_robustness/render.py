"""Static scientific figures from the complete frozen result set."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'results';ART=ROOT/'artifacts'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'svg.hashsalt':'popagent-equal-robustness'})
SYMBOLS=['BTCUSDT','ETHUSDT','SOLUSDT']


def save(fig,name):
    fig.savefig(ART/f'{name}.png',dpi=170,bbox_inches='tight')
    path=OUT/f'{name}.svg';fig.savefig(path,bbox_inches='tight',metadata={'Date':None})
    path.write_text('\n'.join(s.rstrip() for s in path.read_text().splitlines())+'\n')
    plt.close(fig)


def main():
    fig,axes=plt.subplots(1,3,figsize=(14,4),sharey=True)
    for ax,symbol in zip(axes,SYMBOLS):
        for model,label,color in [('equal','Equal forecast','#167d9a'),('A0_price','Price only','#bd536b'),('long_0_5','0.5 long','#999999')]:
            f=pd.read_parquet(ART/f'{symbol}_primary_{model}_equity.parquet')
            daily=f.equity.resample('1D').last()/10000-1
            ax.plot(daily.index,daily,label=label,color=color,lw=1.6 if model=='equal' else 1.0)
        ax.axhline(0,color='#888888',lw=.6,ls='--');ax.set_title(symbol.replace('USDT',''))
        ax.yaxis.set_major_formatter(PercentFormatter(1));ax.grid(axis='y',alpha=.15)
        ax.tick_params(axis='x',rotation=35)
    axes[0].set_ylabel('Cumulative net return');axes[-1].legend(loc='upper left',fontsize=9)
    fig.suptitle('Equal-forecast gains do not transfer consistently to ETH and SOL',fontweight='bold',y=1.06)
    fig.text(.5,-.08,'Jan 2022–Oct 31, 2026 UTC · separate accounts · 6 bp per side + funding · historical simulation',ha='center')
    fig.tight_layout();save(fig,'equal_cross_asset_equity')
    primary=pd.read_csv(OUT/'primary_full_metrics.csv');stress=pd.read_csv(OUT/'sensitivity_full_metrics.csv')
    variants=[('primary','6 bp'),('cost_12bp','12 bp\npolicy rerun'),('fixed_quantities_12bp','12 bp\nsame quantities'),('delay_plus_1h','+1 hour\ninput delay'),('shared_history_2021','Training\nfrom 2021')]
    data=pd.concat([primary,stress]);fig,axes=plt.subplots(1,3,figsize=(14,4),sharey=True)
    for ax,symbol in zip(axes,SYMBOLS):
        values=[data[(data.symbol==symbol)&(data.model=='equal')&(data.variant==v)].iloc[0].net_return for v,_ in variants]
        ax.bar(range(len(values)),values,color=['#167d9a' if x>0 else '#bd536b' for x in values],width=.65)
        for i,v in enumerate(values):ax.text(i,v+(.015 if v>=0 else -.015),f'{100*v:+.1f}%',ha='center',va='bottom' if v>=0 else 'top',fontsize=9)
        ax.set_xticks(range(len(values)),[label for _,label in variants],fontsize=8)
        ax.set_title(symbol.replace('USDT',''));ax.axhline(0,color='#666666',lw=.7);ax.grid(axis='y',alpha=.15)
        ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylim(-.85,.45)
    axes[0].set_ylabel('Full-period cumulative net return')
    fig.suptitle('Frozen sensitivity checks: report every variant, without selecting a winner',fontweight='bold',y=1.06)
    fig.text(.5,-.07,'Same dates and 4-hour cadence · same-quantity repricing is a cost diagnostic, not a capped reoptimized policy',ha='center',fontsize=10)
    fig.tight_layout();save(fig,'equal_sensitivity_checks')


if __name__=='__main__':main()
