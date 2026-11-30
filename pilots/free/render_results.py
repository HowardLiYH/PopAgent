"""Generate compact research tables and a figure from saved results, no fitting."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'


def table(frame,columns):
    lines=['| '+' | '.join(columns)+' |','|'+'|'.join(['---']*len(columns))+'|']
    for row in frame[columns].itertuples(index=False,name=None):
        lines.append('| '+' | '.join(str(v) for v in row)+' |')
    return '\n'.join(lines)


def main():
    f=pd.read_csv(OUT/'financial_metrics.csv');m=pd.read_csv(OUT/'forecast_metrics.csv');ci=pd.read_csv(OUT/'paired_intervals.csv')
    q=f.query("horizon==4 and cost_bps==6 and period=='uninspected_extension'").copy()
    q['Net return']=q.net_return.map(lambda v:f'{v*100:.2f}%')
    q['Max drawdown']=q.max_drawdown.map(lambda v:f'{v*100:.2f}%')
    q['Sharpe (descriptive)']=q.naive_sharpe.map(lambda v:'—' if pd.isna(v) else f'{v:.2f}')
    primary=ci.query("horizon==4 and period=='uninspected_extension' and block_days==7 and candidate=='A2_flow'").iloc[0]
    flow=q.loc[q.model=='A2_flow'].iloc[0];fund=q.loc[q.model=='A1_funding'].iloc[0]
    hist=f.query("horizon==4 and cost_bps==6 and period=='previous_history'").set_index('model')
    costs=f.query("horizon==4 and period=='uninspected_extension' and model in ['A0_price','A1_funding','A2_flow','A2_flow_basis','equal','fixed_share']").pivot(index='model',columns='cost_bps',values='net_return')
    costs=costs.map(lambda v:f'{v*100:.2f}%').reset_index().rename(columns={0:'0 bp',6:'6 bp',12:'12 bp'})
    gate=dict(primary_horizon=4,primary_period='uninspected_extension',candidate='A2_flow',baseline='A1_funding',
        primary_gate_passed=False,decision='INCONCLUSIVE / NO ESCALATION',
        reasons=['Forecast MSE is worse on the extension; its paired improvement interval spans zero.',
                 'Net return is higher, but its paired mean-return difference interval spans zero.',
                 'Full-history strength is not replicated with convincing incremental evidence in the extension.'],
        net_return_difference_percentage_points=float((flow.net_return-fund.net_return)*100),
        mse_improvement_percent_of_zero_mse=float(primary.mse_improvement_fraction_of_zero*100),
        mse_improvement_ci_percent_of_zero_mse=[float(primary.mse_ci_low*100),float(primary.mse_ci_high*100)],
        mean_hourly_return_difference_bps=float(primary.mean_hourly_return_delta_bps),
        mean_hourly_return_difference_ci_bps=[float(primary.return_ci_low_bps),float(primary.return_ci_high_bps)],
        spending_recommendation='Continue only bounded free checks; no subscriptions or production trading.')
    # Derive the necessary forecast/return gate; do not promote the best secondary result.
    necessary=primary.mse_improvement_fraction_of_zero>0 and primary.mse_ci_low>0 and primary.return_ci_low_bps>0
    if necessary:
        raise ValueError('Results changed: manually assess drawdown/practical magnitude before classifying gate')
    (OUT/'pilot_decision.json').write_text(json.dumps(gate,indent=2))
    text=f'''# Stage 2: matched free-data experiment

Protocol was pushed before model runs: [stage 1, 015baf5](https://github.com/HowardLiYH/PopAgent/commit/015baf549b7e94fd09144d8426788112878b6422).

**Decision: the predeclared primary research gate did not pass.** The new extension is inconclusive about incremental trade-flow value. Do not buy data or build the full architecture on these results.

Primary period: April 1 through October 31, 2026 at 00:00 UTC (213 days). There are 1,278 matched four-hour decisions, with no missing decisions. All variants use the same training rows, decision dates, starting equity, policy, 0.5x target cap and 6 basis points per one-way trade. Actual funding, mark changes, delta-quantity costs and final close are included. The common endpoint deliberately excludes the final October day because the November 1 opening mark is outside the downloaded archive window.

{table(q,['model','Net return','Max drawdown','Sharpe (descriptive)'])}

The ensemble averages forecasts of the three nested A0/A1/A2 models before applying the same policy. Its secondary result is not a selected replacement for the predeclared flow test. Fixed-share also combines these three models; it does not test hierarchy, context memory or transfer.

Flow improves net return by {(flow.net_return-fund.net_return)*100:.2f} percentage points, but forecast MSE worsens by {-primary.mse_improvement_fraction_of_zero*100:.3f}% of the zero-forecast MSE. The paired seven-day bootstrap interval for MSE improvement is [{primary.mse_ci_low*100:.3f}%, {primary.mse_ci_high*100:.3f}%]. Mean hourly return improvement is {primary.mean_hourly_return_delta_bps:.3f} bp, interval [{primary.return_ci_low_bps:.3f}, {primary.return_ci_high_bps:.3f}] bp. These intervals concern paired mean differences, not compounded-return confidence bounds. Forecast improvement and trading utility are distinct quantities.

The earlier 2023–March 2026 period has A2 net return {hist.loc['A2_flow','net_return']*100:.2f}% versus A1 {hist.loc['A1_funding','net_return']*100:.2f}%. That historical strength does not establish robustness in the new extension. Some historical periods were already inspected in earlier audits. No prospective performance is claimed.

Cost sensitivity (each scenario reruns the policy, including the no-trade region):

{table(costs,['model','0 bp','6 bp','12 bp'])}

![Extension equity](equity_extension.svg)

All planned 1h/4h/8h/24h results, including negative ones, are in `financial_metrics.csv` and `forecast_metrics.csv`. `paired_intervals.csv` contains marginal paired intervals and 1/7/14-day block sensitivity for the primary horizon. Secondary horizons use seven-day blocks. No multiple-testing-adjusted discovery is claimed. `fit_audit.csv` records training-label maturity for every fit.

Data: 246 monthly Binance archives plus nine official daily mark-price gap repairs, all verified with the exchange's published SHA-256 files. Total archive bytes: {json.loads((OUT/'data_manifest.json').read_text())['bytes']:,}. Source and output provenance is recorded in manifests. No OI or full order-book features are used; mark/trade basis is an explicitly separate ablation. Data files are not redistributed in Git.

Validation: accounting golden cases, independent cash-plus-inventory reconciliation, settlement sign/timing, post-cost target sizing, drift rebalances, final exit, initial drawdown, common training rows and future-mutation checks. Ledger residuals are below {f.max_ledger_error.max():.2e} dollars, and every position is closed at its period endpoint. Execution remains bar-based: settlement mark is approximated by hourly mark-open, timestamp jitter is normalized, and full exchange margin, queue, impact and historical fee-tier behavior are not modeled. Sharpe is descriptive; inference uses paired blocks.
'''
    (OUT/'STAGE2_RESULTS.md').write_text(text)
    fig,ax=plt.subplots(figsize=(10,4.8))
    names=['A0_price','A1_funding','A2_flow','equal','fixed_share','long_0_5']
    for name in names:
        d=pd.read_parquet(ROOT/'artifacts'/f'equity_uninspected_extension_{name}.parquet')
        # Plot daily endpoints for readability; risk metrics use all hourly marks.
        z=d.equity.resample('1D').last()/10000-1
        ax.plot(z.index,z*100,label=name,linewidth=1.5)
    ax.axhline(0,color='gray',linewidth=.7)
    ax.set(title='BTC perpetual: matched 4h pilot, April–October 2026',ylabel='Net return (%)')
    ax.legend(ncol=3,fontsize=8);ax.grid(alpha=.2);fig.tight_layout()
    svg=OUT/'equity_extension.svg'
    fig.savefig(svg);fig.savefig(ROOT/'artifacts/equity_extension.png',dpi=160);plt.close(fig)
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')


if __name__=='__main__': main()
