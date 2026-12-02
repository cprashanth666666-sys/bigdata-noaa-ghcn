"""Held-out checks for the best trigger per state and crop (notebook 11).

Notebook 11 picks each trigger and sets its county thresholds on the same years it
scores. This script re-scores the Corn Belt Gold tables three more ways:
  1. fixed LOYO   - same trigger, threshold set without the scored year
  2. nested LOYO  - trigger choice AND threshold made without the scored year
  3. forward      - same trigger, threshold set on 2000-2015, scored on 2016-2025
All three apply notebook 11's eligibility rule (a county trigger that paid in more than
40% of the years used to set it is not offered), so each scores fewer loss county-years
than the in-sample table; the counts are in the JSON.
plus the in-sample miss rate with 2012 left out of the scoring.
Limits: the yield trend that labels loss years is still fitted on all years, and in
(1) and (3) the trigger itself was chosen on all years.

Run from any folder with an authenticated Databricks CLI:  python sensitivity_holdout.py
Writes sensitivity_holdout.json next to this file.
"""
import json, os, subprocess, tempfile, time
import numpy as np, pandas as pd

WAREHOUSE = os.environ.get("DATABRICKS_WAREHOUSE_ID", "d8487cbf315446a4")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensitivity_holdout.json")

def _api(*args):
    p = subprocess.run(["databricks", "api", *args], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(p.stderr)
    return json.loads(p.stdout)

def q(sql):
    """Run one statement on the SQL warehouse and return [header, *rows]."""
    body = dict(warehouse_id=WAREHOUSE, statement=sql, wait_timeout="50s", catalog="workspace", schema="default")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "body.json")
        with open(path, "w") as fh:
            json.dump(body, fh)
        r = _api("post", "/api/2.0/sql/statements", "--json", "@" + path)
    while r["status"]["state"] in ("PENDING", "RUNNING"):
        time.sleep(5)
        r = _api("get", "/api/2.0/sql/statements/" + r["statement_id"])
    if r["status"]["state"] != "SUCCEEDED":
        raise SystemExit(r["status"])
    man = r["manifest"]
    rows = r.get("result", {}).get("data_array", [])
    for chunk in range(1, man.get("total_chunk_count", 1)):
        rows += _api("get", f"/api/2.0/sql/statements/{r['statement_id']}/result/chunks/{chunk}")["data_array"]
    if len(rows) != man["total_row_count"]:
        raise SystemExit(f"got {len(rows)} of {man['total_row_count']} rows")
    return [[c["name"] for c in man["schema"]["columns"]]] + rows

ST="('17','18','19','27','31')"
def df(sql):
    r=q(sql)
    return pd.DataFrame(r[1:],columns=r[0])
w=df(f"select county_fips,year,season_prcp_mm,min_30d_prcp_mm,days_tmax_gt30,days_tmax_gt35 from county_year_weather_features where substr(county_fips,1,2) in {ST}")
d=df(f"select county_fips,year,longest_dry_spell_days from county_year_dry_spell where substr(county_fips,1,2) in {ST}")
l=df(f"select county_fips,crop,year,is_loss from county_yield_trend where substr(county_fips,1,2) in {ST}")
for x in (w,d,l): x['year']=x.year.astype(int)
l['is_loss']=l.is_loss.astype(str).str.lower().eq('true')
IDX={"season_prcp_low":(w,"season_prcp_mm",-1),"min30_prcp_low":(w,"min_30d_prcp_mm",-1),"heat_gt30_high":(w,"days_tmax_gt30",1),"heat_gt35_high":(w,"days_tmax_gt35",1),"dry_spell_long":(d,"longest_dry_spell_days",1)}
FREQ=[.30,.25,.20,.15,.10]
stress={}
for n,(t,c,s) in IDX.items():
    a=t[['county_fips','year',c]].dropna()
    for f,g in a.groupby('county_fips'): stress[(f,n)]=dict(zip(g.year,s*g[c].astype(float)))
losses={k:dict(zip(g.year,g.is_loss)) for k,g in l.groupby(['county_fips','crop'])}
def evaluate(excl=None, loyo=False):
    """pooled counts per (state,crop,index,freq); excl: year removed entirely (selection+threshold); loyo handled by caller"""
    out={}
    for (fips,crop),ld in losses.items():
        for n in IDX:
            sd=stress.get((fips,n))
            if not sd: continue
            vals=np.array([v for y,v in sd.items() if y!=excl])
            yrs=[y for y in sd if y in ld and y!=excl]
            if len(vals)==0 or not yrs: continue
            for p in FREQ:
                thr=np.percentile(vals,100*(1-p))
                trig=np.array([sd[y]>=thr for y in yrs]); lo=np.array([ld[y] for y in yrs])
                ny,nl,nt=len(yrs),lo.sum(),trig.sum()
                if not(ny>=12 - (1 if excl else 0) and nl>0 and nt/ny<=0.40 and ny>nl): continue
                k=(fips[:2],crop,n,p)
                c=out.setdefault(k,np.zeros(5))
                c+=[ny,nl,nt,(trig&lo).sum(),(trig&~lo).sum()]
    return out
def best(out):
    res={}
    for (st,crop,n,p),(ny,nl,nt,hit,fa) in out.items():
        miss=(nl-hit)/nl; far=fa/(ny-nl)
        if round(far,4)<=0.25 and nl>=10:
            key=(round(miss,4),round(far,4),p)
            if (st,crop) not in res or key<res[(st,crop)][0]: res[(st,crop)]=(key,n,p,int(nl),int(hit))
    return res
full=evaluate(); B=best(full)
print("REPRODUCTION")
for k in sorted(B): print(k,B[k][1],B[k][2],"loss",B[k][3],"miss",B[k][0][0],"fa",B[k][0][1])
# nested leave-one-year-out: choose trigger and thresholds without year Y, then score year Y
tot={k:np.zeros(6) for k in B}   # loss, hit, nonloss, fa, payouts, n
fixed={k:np.zeros(4) for k in B} # chosen trigger fixed, thresholds LOYO
for Y in range(2000,2026):
    bY=best(evaluate(excl=Y))
    for k in B:
        st,crop=k
        for mode in ("nested","fixed"):
            if mode=="nested":
                if k not in bY: continue
                n,p=bY[k][1],bY[k][2]
            else: n,p=B[k][1],B[k][2]
            for (fips,c),ld in losses.items():
                if c!=crop or fips[:2]!=st or Y not in ld: continue
                sd=stress.get((fips,n))
                if not sd or Y not in sd: continue
                others=np.array([v for y,v in sd.items() if y!=Y])
                yrs=[y for y in sd if y in ld and y!=Y]
                if len(yrs)<11 or len(others)==0: continue
                thr=np.percentile(others,100*(1-p))
                if np.mean([sd[y]>=thr for y in yrs])>0.40 or not any(ld[y] for y in yrs): continue
                t=sd[Y]>=thr; lo=ld[Y]
                if mode=="nested": tot[k]+=[lo,t and lo,not lo,t and not lo,t,1]
                else: fixed[k]+=[lo,t and lo,not lo,t and not lo]
res={}
print("\nstate crop | in-sample miss | LOYO fixed miss/fa | nested LOYO miss/fa/payrate | ex-2012 miss (same trigger, loss years excl 2012)")
for k in sorted(B):
    L,H,NL,FA,P,N=tot[k]; fl,fh,fnl,ffa=fixed[k]
    # same chosen trigger and thresholds, scoring only non-2012 years
    st,crop=k; n,p=B[k][1],B[k][2]; c=np.zeros(2); keep=np.zeros(2)
    for (fips,cc),ld in losses.items():
        if cc!=crop or fips[:2]!=st: continue
        sd=stress.get((fips,n))
        if not sd: continue
        yrs=[y for y in sd if y in ld]; thr=np.percentile(list(sd.values()),100*(1-p))
        tr=[sd[y]>=thr for y in yrs]; nl=sum(ld[y] for y in yrs)
        if not(len(yrs)>=12 and nl>0 and sum(tr)/len(yrs)<=.4 and len(yrs)>nl): continue
        for y,t in zip(yrs,tr):
            if y!=2012 and ld[y]: c+=[1,not t]
            if y==2012 and ld[y]: keep+=[1,not t]
    r=dict(state=st,crop=crop,index=n,freq=p,insample=B[k][0][0],nested_loss=int(L),loyo_fixed_loss=int(fl),loyo_fixed=(fl-fh)/fl,loyo_fixed_fa=ffa/fnl,nested=(L-H)/L,nested_fa=FA/NL,nested_pay=P/N,
           ex2012_miss=c[1]/c[0],ex2012_loss=int(c[0]),y2012_miss=keep[1]/keep[0] if keep[0] else None,y2012_loss=int(keep[0]),loss=B[k][3])
    res[f"{st}_{crop}"]=r
    print(k, f"{r['insample']:.3f} | {r['loyo_fixed']:.3f}/{r['loyo_fixed_fa']:.3f} | {r['nested']:.3f}/{r['nested_fa']:.3f}/{r['nested_pay']:.3f} | {r['ex2012_miss']:.3f} (n={r['ex2012_loss']}), 2012 {r['y2012_miss']} (n={r['y2012_loss']})")

# 3. forward-time split: thresholds from 2000-2015, scored on 2016-2025.
print("\nforward split (thresholds 2000-2015, scored 2016-2025)")
for key, r in sorted(res.items()):
    st, crop, n, p = r["state"], r["crop"], r["index"], r["freq"]
    hit = nloss = fa = nok = 0
    for (fips, c), ld in losses.items():
        if c != crop or fips[:2] != st:
            continue
        sd = stress.get((fips, n), {})
        train = [v for y, v in sd.items() if y <= 2015]
        past = [y for y in sd if y <= 2015 and y in ld]
        if len(past) < 12:
            continue
        thr = np.percentile(train, 100 * (1 - p))
        if np.mean([sd[y] >= thr for y in past]) > 0.40:   # notebook 11's rule, on past years only
            continue
        for y, v in sd.items():
            if y > 2015 and y in ld:
                t = v >= thr
                if ld[y]:
                    nloss += 1; hit += t
                else:
                    nok += 1; fa += t
    r.update(fwd_loss=int(nloss), fwd_missed=int(nloss - hit), fwd_miss=float((nloss - hit) / nloss),
             fwd_fa=float(fa / nok), fwd_pay=float((hit + fa) / (nloss + nok)))
    print(key, f"loss {nloss} missed {nloss - hit} miss {r['fwd_miss']:.3f} fa {r['fwd_fa']:.3f} payrate {r['fwd_pay']:.3f}")
with open(OUT, "w") as fh:
    json.dump(res, fh, indent=1, default=float)
