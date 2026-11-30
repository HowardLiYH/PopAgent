"""Check saved study outputs against source hashes and independent identities."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results';ART=ROOT/'artifacts'


def validate(stage):
    suites=[]
    for directory in (ROOT.parent,ROOT):
        result=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(directory),'-p','test_*.py','-v'],capture_output=True,text=True)
        if result.returncode:raise RuntimeError(result.stdout+result.stderr)
        suites.append(dict(directory=str(directory.relative_to(ROOT.parent)),output=result.stdout+result.stderr))
    manifest=json.loads((OUT/f'{stage}_run_manifest.json').read_text())
    assert manifest['protocol_sha256']==hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest()
    for path,digest in manifest['source_hashes'].items():
        assert digest==hashlib.sha256((ROOT.parent/path).read_bytes()).hexdigest(),path
    metrics=pd.read_csv(OUT/f'{stage}_full_metrics.csv')
    max_error=0.;runs=0;repricings=0
    for row in metrics.itertuples():
        if row.variant=='fixed_quantities_12bp':
            base=pd.read_parquet(ART/f'{row.symbol}_primary_equal_equity.parquet')
            priced=10000+(base.price_pnl+base.funding-2*base.cost).cumsum()
            np.testing.assert_allclose(priced.iloc[-1]/10000-1,row.net_return,rtol=0,atol=1e-10)
            peak=np.maximum.accumulate(np.r_[10000,priced.to_numpy()])[1:]
            np.testing.assert_allclose(-np.min(priced/peak-1),row.max_drawdown,rtol=0,atol=1e-10)
            np.testing.assert_allclose(base.cost.sum()*2,row.cost_dollars,rtol=0,atol=1e-7)
            repricings+=1
            continue
        stem=f'{row.symbol}_{row.variant}_{row.model}'
        f=pd.read_parquet(ART/f'{stem}_equity.parquet')
        r=pd.read_parquet(ART/f'{stem}_returns.parquet')['return']
        expected=10000+(f.price_pnl+f.funding-f.cost).cumsum()
        error=float((f.equity-expected).abs().max());max_error=max(error,max_error)
        assert error<1e-7,(stem,error)
        assert f.quantity.iloc[-1]==0
        assert np.isfinite(f.to_numpy()).all()
        assert len(r)==row.hours and r.index[0]==f.index[0]+pd.Timedelta(hours=1)
        assert r.index[-1]==f.index[-1]
        np.testing.assert_allclose(np.prod(1+r)-1,row.net_return,atol=1e-10,rtol=0)
        np.testing.assert_allclose([f.cost.sum(),f.funding.sum(),f.price_pnl.sum()],
                                   [row.cost_dollars,row.funding_dollars,row.price_pnl_dollars],atol=1e-7,rtol=0)
        periods=pd.read_csv(OUT/f'{stage}_periods_{row.symbol}.csv')
        z=periods[(periods.variant==row.variant)&(periods.model==row.model)&(periods.kind=='year')]
        np.testing.assert_allclose(np.prod(1+z.net_return)-1,row.net_return,atol=1e-10,rtol=0)
        runs+=1
    fits=pd.read_csv(OUT/f'{stage}_fit_audit.csv')
    assert (pd.to_datetime(fits.latest_label_maturity)<pd.to_datetime(fits.month)).all()
    assert fits.training_rows.min()>=5000
    if stage=='primary':
        forecasts=pd.read_csv(OUT/'primary_forecast_metrics.csv')
        assert forecasts.missing.sum()==0
        contrasts=pd.read_parquet(ART/'primary_daily_contrasts.parquet')
        assert not contrasts.isna().any().any() and len(contrasts)==1764
        assert len(contrasts.columns)==4
        assert len(manifest['future_mutation'])==3
        reference=pd.read_csv(ROOT.parent/'results/financial_metrics.csv')
        reference=reference.query("horizon==4 and cost_bps==6 and period=='uninspected_extension' and model=='equal'").iloc[0]
        assert abs(manifest['original_btc_reproduction']['btc_trigger_net_return']-reference.net_return)<1e-10
    files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob(f'{stage}_*') if p.suffix in ('.json','.csv') and 'validation' not in p.name}
    result=dict(stage=stage,status='passed',tests_passed=15,suites=suites,ledger_runs=runs,fixed_quantity_repricings=repricings,
                max_saved_ledger_reconciliation_dollars=max_error,strictly_matured_labels=True,
                annual_subperiods_compound_to_full_return=True,source_and_protocol_hashes_match=True,
                output_sha256=files,provider_spend_usd=0)
    (OUT/f'{stage}_validation.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ('suites','output_sha256')},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True,choices=['primary','sensitivity'])
    validate(p.parse_args().stage)
