"""Generate compact review tables from saved results; never select a strategy."""
from pathlib import Path
import argparse
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'results'
SYMBOLS=['BTCUSDT','ETHUSDT','SOLUSDT']


def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+
                     ['| '+' | '.join(map(str,row))+' |' for row in rows])


def pct(x):return f'{100*x:+.2f}%'


def primary():
    f=pd.read_csv(OUT/'primary_full_metrics.csv');c=pd.read_csv(OUT/'primary_joint_intervals.csv')
    periods=pd.concat([pd.read_csv(OUT/f'primary_periods_{s}.csv') for s in SYMBOLS])
    fresh=pd.read_csv(OUT/'primary_fresh_start_metrics.csv');diag=pd.read_csv(OUT/'primary_diagnostics.csv')
    forecast=pd.read_csv(OUT/'primary_forecast_metrics.csv')
    eq=f[f.model=='equal'].set_index('symbol');a0=f[f.model=='A0_price'].set_index('symbol')
    ci=c[c.block_days==7]
    gate=bool((eq.loc[['ETHUSDT','SOLUSDT'],'net_return']>0).all() and (ci.adjusted_low>0).all()
              and (ci[ci.contrast.str.endswith('_vs_A0')].annual_arithmetic_mean>.02).all())
    roll=[]
    for s in SYMBOLS:
        z=periods[(periods.symbol==s)&(periods.model=='equal')&(periods.kind=='rolling12')]
        roll.append([s,f'{int((z.net_return>0).sum())}/{len(z)}',pct(z.net_return.min()),pct(z.net_return.median()),pct(z.net_return.max())])
    annual=periods.query("model=='equal' and kind=='year'").pivot(index='label',columns='symbol',values='net_return')
    forecast_rows=[]
    for symbol in SYMBOLS:
        z=forecast[(forecast.symbol==symbol)&(forecast.kind=='full')].set_index('model')
        forecast_rows.append([symbol,f"{z.loc['equal','ic']:.4f}",pct(z.loc['equal','mse_skill_vs_zero']),pct(1-z.loc['equal','mse']/z.loc['A0_price','mse'])])
    text=f'''# Stage 2: unchanged equal-forecast model across assets and periods

**The cross-asset replication gate {'passes' if gate else 'fails'}.** ETH and SOL both lose money over the full period, and none of the four primary adjusted intervals excludes zero. BTC's original flat-start April–October 2026 result reproduces exactly, but it does not describe the other assets or the 2022 downturn. These are historical simulated net results, not live returns.

The protocol was committed in `dc4e578` before new performance was inspected. The only data-validation exception, committed in `8d4dcd7` before SOL evaluation, is documented in [DATA_NOTE.md](../DATA_NOTE.md). No model settings were selected using these results. Equal weighting means averaging three forecasts within each asset, then applying the existing trading policy. Each asset has a separate $10,000 account; this is not a three-asset portfolio.

## Full-period matched comparison

2022-01-01 00:00 through 2026-10-31 00:00 UTC: 1,764 days, 42,336 hours, 10,584 four-hour decisions per asset. Six basis points per side includes the assumed fee/slippage charge; actual recorded funding payments and final closing costs are included. The 0.5 limit is a target exposure cap at rebalances; exposure can drift between them. Cash earns zero; collateral yield is not modeled.

{table(['Asset','Equal net return','Equal CAGR','Equal maximum drawdown','Price-only net','0.5 long net'],[[s,pct(eq.loc[s,'net_return']),pct(eq.loc[s,'cagr']),f"{100*eq.loc[s,'max_drawdown']:.2f}%",pct(a0.loc[s,'net_return']),pct(f[(f.symbol==s)&(f.model=='long_0_5')].iloc[0].net_return)] for s in SYMBOLS])}

{table(['Asset','Cash','Price only','Price + funding','Price + funding + flow','Equal forecast'],[[s]+[pct(f[(f.symbol==s)&(f.model==m)].iloc[0].net_return) for m in ['cash','A0_price','A1_funding','A2_flow','equal']] for s in SYMBOLS])}

The stronger BTC flow-only result is disclosed as a comparator, not promoted to a new winner after observing it. ETH's improvement relative to a worse price-only strategy does not imply a profitable strategy.

## Calendar years and rolling windows

These rows attribute returns from one continuous replay, with positions carried across boundaries. They do not reset equity or positions at each year. Calendar 2026 stops at October 31 00:00 UTC (303 days), so it is partial.

{table(['Period','BTC','ETH','SOL'],[[label[:4]+(' (partial)' if label.startswith('2026') else '')]+[pct(row[s]) for s in SYMBOLS] for label,row in annual.iterrows()])}

{table(['Asset','Positive rolling 12-month windows','Worst','Median','Best'],roll)}

There are 46 overlapping completed 12-calendar-month windows, ending monthly from January 2023 through October 2026. Their counts are descriptive, not 46 independent trials. All 58 monthly and 20 quarterly rows, including final partial periods, are retained in the per-asset CSVs.

For comparison with the result that motivated the follow-up, independent fresh-flat-start April 1–October 31 2026 returns are:

{table(['Asset','Equal','Price only','0.5 long'],[[s]+[pct(fresh[(fresh.symbol==s)&(fresh.label=='2026-04-to-10')&(fresh.model==m)].iloc[0].net_return) for m in ['equal','A0_price','long_0_5']] for s in SYMBOLS])}

Fresh-flat annual and 2026 Q1 reruns are in `primary_fresh_start_metrics.csv`. Boundary resets change entry costs and the state of the no-trade region, so they need not equal continuous-return attribution. The original BTC trigger return and its cost/drawdown metrics match to absolute tolerance 1e-8; saved BTC forecasts from 2023 onward match within 1e-14.

## Joint uncertainty and declared gate

Each interval estimates an annual arithmetic equivalent of mean daily net return (or the paired daily-return difference), **not** CAGR, total return, or a forecast of next year's return. Values below are percentage points per year. Five thousand circular date-block resamples use the same sampled dates for all four comparisons, preserving shared market shocks. Seven days is the primary block length.

{table(['Comparison','Mean, pp/year','Marginal 95% interval','Bonferroni 98.75% interval'],[[r.contrast,f'{100*r.annual_arithmetic_mean:+.2f}',f'[{100*r.ci95_low:+.2f}, {100*r.ci95_high:+.2f}]',f'[{100*r.adjusted_low:+.2f}, {100*r.adjusted_high:+.2f}]'] for r in ci.itertuples()])}

The four 98.75% intervals use a Bonferroni family adjustment targeting at least 95% joint coverage, subject to the bootstrap approximation. Neither the one-day nor the fourteen-day block check changes the conclusion that all four intervals include zero. Regime changes, historical selection of equal weighting and the small number of assets remain limitations that this adjustment cannot remove. BTC and period-by-period comparisons are descriptive.

## Exposure and concentration diagnostics

{table(['Asset','Mean signed weight','Mean absolute weight','Long / short / flat hours','Descriptive daily market beta','Return with best 5 days set to zero'],[[r.symbol,f'{r.mean_signed_weight:.3f}',f'{r.mean_abs_weight:.3f}',f'{100*r.fraction_long:.1f}% / {100*r.fraction_short:.1f}% / {100*r.fraction_flat:.1f}%',f'{r.descriptive_market_beta:.3f}',pct(r.net_return_without_best5_days)] for r in diag[diag.model=='equal'].itertuples()])}

Deleting the five best days is an outcome-deletion stress, not a tradable alternative. OLS beta/intercept are descriptive; they do not establish statistically significant alpha. Cost, funding, turnover, and all component forecast MSE/IC values are retained in CSVs.

{table(['Asset','Equal forecast IC','MSE skill versus zero','MSE reduction versus price only'],forecast_rows)}

## Data and checks

Provider/API/cloud spend: **$0**. The manifest contains 711 monthly ZIPs plus 25 official daily repairs, totaling 13,798,334 compressed bytes. Every file matched its official SHA-256 checksum. Complete hourly price/mark coverage was required; no forward-filled prices were used. BTC/ETH histories start in January 2020 and SOL in October 2020. Monthly model refits use only matured prior labels with training-only preprocessing.

[Binance documents its public monthly/daily files, futures kline schema and checksum verification](https://github.com/binance/binance-public-data). The taker-buy volume is already available in the kline archives, so this pilot does not require paid trade-flow feeds. Binance also notes archives can be revised: saved hashes make this run identifiable, but do not prove the historical data version was available at each original decision time.

Fifteen tests pass, including the original accounting/causality tests and new transfer/calendar/transition checks. Saved ledger identities reconcile within $1e-7; annual returns compound to full-period returns. Future-data mutation leaves past features/forecasts unchanged on all three assets. `primary_validation.json` records checks and result hashes.

Execution remains an hourly-bar approximation using trade-open fills and hourly proxy funding marks. It lacks an order book, queue, impact and full margin/liquidation simulation. Surviving large-cap assets on one venue do not establish generalization to other markets. This is post-selection historical robustness, not an untouched prospective test.

Stage 3 will report the already declared higher-cost, extra-delay, common-history and SOL transition-interpretation checks without replacing this failed primary result.
'''
    (OUT/'STAGE2_PRIMARY.md').write_text(text)
    (OUT/'primary_gate.json').write_text(json.dumps(dict(strong_replication_gate_passed=gate,
        positive_terminal_new_assets=bool((eq.loc[['ETHUSDT','SOLUSDT'],'net_return']>0).all()),
        adjusted_intervals_all_above_zero=bool((ci.adjusted_low>0).all()),
        incremental_annual_mean_above_two_points_both=bool((ci[ci.contrast.str.endswith('_vs_A0')].annual_arithmetic_mean>.02).all())),indent=2))
    print(OUT/'STAGE2_PRIMARY.md')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['primary'],required=True);p.parse_args()
    primary()
