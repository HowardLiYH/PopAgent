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


def sensitivity():
    original=pd.read_csv(OUT/'primary_full_metrics.csv');stress=pd.read_csv(OUT/'sensitivity_full_metrics.csv')
    all_metrics=pd.concat([original,stress]);eq=all_metrics[all_metrics.model=='equal'].set_index(['symbol','variant'])
    variants=[('primary','Primary: 6 bp'),('cost_12bp','12 bp, policy rerun'),('fixed_quantities_12bp','12 bp, original quantities'),
              ('delay_plus_1h','Extra hour of input delay'),('shared_history_2021','All training starts in 2021')]
    rows=[[label]+[pct(eq.loc[(s,v),'net_return']) for s in SYMBOLS] for v,label in variants]
    diagnostics=pd.read_csv(OUT/'primary_diagnostics.csv');base=original[original.model=='equal'].set_index('symbol')
    fresh=pd.read_csv(OUT/'primary_fresh_start_metrics.csv')
    annual=pd.concat([pd.read_csv(OUT/f'primary_periods_{s}.csv') for s in SYMBOLS]).query("model=='equal' and kind=='year'")
    annual=annual.pivot(index='label',columns='symbol',values='net_return')
    sol_delta=eq.loc[('SOLUSDT','transition_elapsed_interval'),'net_return']-eq.loc[('SOLUSDT','primary'),'net_return']
    comp=[];forecast=pd.read_csv(OUT/'primary_forecast_metrics.csv')
    for (symbol,kind,label),z in forecast.groupby(['symbol','kind','label']):
        z=z.set_index('model')
        for component in ['A0_price','A1_funding','A2_flow']:
            comp.append(dict(symbol=symbol,kind=kind,label=label,component=component,
                equal_mse=z.loc['equal','mse'],component_mse=z.loc[component,'mse'],
                equal_mse_reduction_fraction=1-z.loc['equal','mse']/z.loc[component,'mse']))
    pd.DataFrame(comp).to_csv(OUT/'forecast_component_comparisons.csv',index=False)
    text=f'''# Final robustness result: do not spend on this signal yet

**The equal-forecast result does not hold consistently across periods and ETH/SOL.** The original BTC April–October 2026 gain reproduces, but the frozen cross-asset replication gate fails. Higher costs, a one-hour information delay, and a common training start do not rescue ETH or SOL. Keep this as a free research benchmark; the evidence does not justify paid data, a larger agent system, or live deployment on the strength of this signal.

This follow-up averaged the price-only, price-plus-funding and price-plus-funding-plus-flow forecasts within each asset, then used the original trading policy. The three independent asset accounts each start at $10,000. All settings were held fixed: four-hour cadence, monthly expanding ridge fits, train-only preprocessing, strictly matured labels, 0.5 target cap, six-basis-point primary per-side cost and actual settlement events. No LLM or paid API was needed.

## What replicated and what failed

Fresh-flat-start April 1–October 31 2026 equal returns: {', '.join(s.replace('USDT','')+' '+pct(fresh[(fresh.symbol==s)&(fresh.model=='equal')&(fresh.label=='2026-04-to-10')].iloc[0].net_return) for s in SYMBOLS)}. The BTC ledger metrics reproduce the original run to 1e-8, and saved forecasts match to 1e-14. ETH/SOL fail even on the same dates that made BTC look promising.

Full-period continuous replay is January 1, 2022 through October 31, 2026 00:00 UTC. These are cumulative net returns over roughly 4.83 years, not annual returns.

{table(['Asset','Equal cumulative net','CAGR','Maximum drawdown'],[[s,pct(base.loc[s,'net_return']),pct(base.loc[s,'cagr']),f"{100*base.loc[s,'max_drawdown']:.2f}%"] for s in SYMBOLS])}

{table(['Calendar period','BTC','ETH','SOL'],[[label[:4]+(' (partial)' if label.startswith('2026') else '')]+[pct(row[s]) for s in SYMBOLS] for label,row in annual.iterrows()])}

All assets lose in 2022. ETH and SOL also lose in 2025, while ETH loses in partial 2026. Positive rolling 12-month counts are 35/46 for BTC, 19/46 for ETH and 20/46 for SOL. The overlapping windows share observations and must not be counted as independent replications. Annual, quarterly, monthly, rolling and fresh-start results are retained, including losing periods.

![Continuous equity comparison](equal_cross_asset_equity.svg)

All four declared ETH/SOL contrasts—equal versus cash and equal versus price-only—have adjusted intervals containing zero. Seven-day common-date block bootstrap intervals, with one/fourteen-day sensitivity checks and Bonferroni adjustment, support **insufficient evidence of a transferable advantage**. They do not prove the true advantage is exactly zero. The intervals concern annualized mean daily returns, not CAGR. See [the complete primary report](STAGE2_PRIMARY.md) for values and assumptions.

## Every declared sensitivity

{table(['Equal-forecast variant','BTC','ETH','SOL'],rows)}

![Sensitivity comparison](equal_sensitivity_checks.svg)

The two cost checks answer different questions. Re-running the policy at 12 bp changes its no-trade threshold, positions and turnover; it can improve or worsen gross returns. Charging 12 bp on the original 6 bp quantities holds the trades and gross funding/price cash flows fixed, then subtracts the additional fees. It does not hold portfolio weights fixed because lower equity changes the denominator. In that diagnostic, maximum absolute exposure rises to {eq.loc[('BTCUSDT','fixed_quantities_12bp'),'max_abs_weight']:.2f} for BTC, {eq.loc[('ETHUSDT','fixed_quantities_12bp'),'max_abs_weight']:.2f} for ETH and {eq.loc[('SOLUSDT','fixed_quantities_12bp'),'max_abs_weight']:.2f} for SOL; it is not an implementation of the original capped policy.

For BTC, the original-quantity stress reduces +15.93% to +2.33%, while re-running the policy produces -37.80%. Neither should be substituted for the other. SOL improves to -5.55% under the higher-cost policy but still loses; selecting that setting after seeing the result would be a new tuning exercise.

The input-delay check uses features and decision state one additional hour old, then refits under that same rule. It tests information-delay sensitivity, not a literal replay of unchanged orders executed an hour late. The common-history check fits all assets using examples from January 2021 onward; trailing features may use observations before that cutoff, as they would at the time.

The additional SOL funding-transition diagnostic yields {pct(eq.loc[('SOLUSDT','transition_elapsed_interval'),'net_return'])}, a {100*sol_delta:+.3f} percentage-point change from primary. It preserves every funding payment and changes only the denominator of one historical feature observation. The conclusion survives that ambiguity. The [data note](../DATA_NOTE.md) was committed before SOL performance was computed; the primary protocol was not rewritten.

## Why the attractive BTC window is not enough

BTC has only +3.11% simulated CAGR over the broad sample, with a 30.14% drawdown. Removing its five best daily returns changes +15.93% to -6.89%; the same stress leaves ETH and SOL at -47.83% and -63.73%. This is a concentration diagnostic, not a strategy that could know which days to omit. A 0.5 long comparator returns +26.16%, -13.25% and +40.22% on BTC/ETH/SOL respectively, with different and generally larger drawdowns. Absolute return alone therefore does not establish risk-adjusted superiority.

Full-period equal-forecast MSE is worse than a zero-return forecast on all three assets. Forecast loss, trading P&L, and incremental advantage over price-only are different questions; the trading policy is nonlinear and includes turnover penalties. Component forecast losses are provided in `forecast_component_comparisons.csv`. We do not replace the selected equal model with the best-looking component after this test.

{table(['Asset','Price P&L / initial equity','Funding / initial equity','Costs / initial equity','Net'],[[s,pct(base.loc[s,'price_pnl_dollars']/10000),pct(base.loc[s,'funding_dollars']/10000),pct(-base.loc[s,'cost_dollars']/10000),pct(base.loc[s,'net_return'])] for s in SYMBOLS])}

These dollar-attribution ratios sum to net return because all dollar flows are divided by the same initial $10,000. They are not annual yields or compounded standalone strategies.

## Reproducibility, free access and limits

**$0 provider/API/cloud spend.** The local run used 736 checksum-verified official ZIPs totaling about 13.8 MB: 711 monthly and 25 daily gap repairs. Missing hourly bars were repaired only from complete official daily files. Price data were not interpolated. [Binance documents the free public files, futures schema, checksums and potential archive revisions](https://github.com/binance/binance-public-data). Input hashes identify this exact historical snapshot; they cannot establish that the same revised files were available years ago.

Fifteen automated tests pass. Eighteen primary and 32 sensitivity continuous ledger replays reconcile within $1e-7, all positions close, and calendar-year returns compound to the corresponding full run. Three fixed-quantity repricings are checked independently. Forecasts use identical decision dates across comparators, and mutation of future data cannot change prior forecasts. Raw data, forecasts, fills and hourly equity stay local; compact results, source/input hashes, reports and figures are on GitHub.

The study uses hourly trade-open fills and proxy settlement marks. It does not model queue position, impact, intrahour liquidation, exchange outages, collateral yield or full margin rules. The three assets share crypto-market shocks, all survive to the end of the sample, and equal weighting was selected after an encouraging BTC result. This is retrospective robustness evidence, not prospective trading validation.

The useful next step, if this research continues, is a frozen forward paper record using free observations and the existing code. New feature or parameter exploration should be logged as a separate hypothesis and assessed on later untouched data. Paid liquidation data or a more complex agent architecture is not supported by these results.

Reproduction commands and the staged GitHub history are linked in [the follow-up README](../README.md). The earlier liquidation feasibility decision is unchanged; this follow-up tests price, funding and flow only.
'''
    (OUT/'FINAL_ROBUSTNESS.md').write_text(text)
    print(OUT/'FINAL_ROBUSTNESS.md')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['primary','sensitivity'],required=True);a=p.parse_args()
    (primary if a.stage=='primary' else sensitivity)()
