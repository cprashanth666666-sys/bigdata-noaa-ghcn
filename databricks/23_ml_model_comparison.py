# Databricks notebook source
# ML model comparison: do supervised models beat the percentile weather trigger?
#
# Inputs : county_year_weather_features (08), county_year_dry_spell (09), county_yield_trend (10)
# Outputs (workspace.default):
#   ml_model_comparison   one row per crop and model: out-of-sample R2 or AUC, realised pay rate, miss rate,
#                         false-alarm rate, lift over a random trigger, and the hyperparameters chosen
#   ml_feature_importance permutation importance of the best classifier per crop
#
# Question
#   Notebook 11 scores a percentile trigger. This notebook asks whether a fitted model that sees the same weather
#   (and nothing else) predicts loss years better, so the trigger design can be defended against an ML alternative.
#
# Design (read before trusting any number)
#   - Same scope and labels as the trigger work: Corn Belt counties, loss = yield < 85% of trend (notebook 10).
#   - Features: five weather indexes from notebooks 08 and 09, each also as a county-relative z-score, plus state.
#     No yield, no trend and no year are used as features (they would leak the answer or the time trend).
#   - Forward split, as in docs/final/sensitivity_holdout.py: fit on 2000-2015, test on 2016-2025.
#   - Hyperparameters are chosen ONLY on the training years with GroupKFold by YEAR. Counties share a year's
#     weather, so a random split would put the same drought year in both train and validation.
#   - Every model produces a risk score. A pay threshold is set on the TRAINING scores so that the model pays in
#     PAY_RATE of training rows, then applied to the test years. We report the REALISED test pay rate, because
#     miss rates are only comparable at equal pay rates. Lift = (random miss rate) - (model miss rate), where a random
#     trigger paying at the same realised rate misses 1 - pay rate of losses.
#   - Fitted models often pay less often than the trigger on the test years, so miss_at_trigger_pay_rate also reports
#     each model's miss rate when it is forced to pay in the same share of test rows as the percentile trigger.
#   - Baseline: the notebook 11 rule rebuilt on the same split (county percentile threshold from 2000-2015, best of
#     five indexes per state and crop, same FA_CAP and MAX_TRIGGER_RATE). Thresholds and index choice are NOT in-sample here.
# Limits
#   - Roughly 20 to 26 yearly points per county and about 4,000 to 5,000 training rows per crop. Flexible models can
#     overfit; that is part of what is being measured.
#   - The loss label still comes from a trend fitted on all years (same limit as sensitivity_holdout.py).
#   - Needs scikit-learn (preinstalled on Databricks ML and serverless runtimes; otherwise %pip install scikit-learn).

# COMMAND ----------

import json
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              HistGradientBoostingClassifier, HistGradientBoostingRegressor)
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import r2_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CORN_BELT = ["17", "18", "19", "27", "31"]            # IL, IN, IA, MN, NE
TRAIN_YEARS, TEST_YEARS = (2000, 2015), (2016, 2025)
PAY_RATE = 0.20                                        # share of training rows each model is set to pay
FA_CAP, MAX_TRIGGER_RATE, MIN_YEARS = 0.25, 0.40, 12   # same rules as notebook 11
SEED = 42
INDEX_COLS = ["season_prcp_mm", "min_30d_prcp_mm", "days_tmax_gt30", "days_tmax_gt35", "longest_dry_spell_days"]
SIGN = {"season_prcp_mm": -1, "min_30d_prcp_mm": -1, "days_tmax_gt30": 1, "days_tmax_gt35": 1,
        "longest_dry_spell_days": 1}                   # +1 = a high value is bad, -1 = a low value is bad (as notebook 11)

# COMMAND ----------

# Pure pandas section: everything below this line up to the Spark cell runs without Spark, so it can be tested alone.

def add_features(df, ref_years=TRAIN_YEARS):
    """Add county-relative z-scores of each index. Mean and std come from the reference (training) years only,
    so no test-year weather enters them. They use weather only, never yield."""
    ref = df[df.year.between(*ref_years)]
    stats = ref.groupby("county_fips")[INDEX_COLS].agg(["mean", "std"])
    out = df.copy()
    for c in INDEX_COLS:
        mu = out.county_fips.map(stats[(c, "mean")])
        sd = out.county_fips.map(stats[(c, "std")]).replace(0, np.nan)
        # stress sign applied so that a larger z always means worse weather, for every index
        out["z_" + c] = (SIGN[c] * (out[c] - mu) / sd).fillna(0.0)
    out["state"] = out.county_fips.str[:2]
    for s in CORN_BELT:
        out["st_" + s] = (out.state == s).astype(float)
    return out

FEATURES = INDEX_COLS + ["z_" + c for c in INDEX_COLS] + ["st_" + s for s in CORN_BELT]


def miss_fa(score_trig, loss):
    """Miss rate = losses with no payout / losses. False-alarm rate = payouts with no loss / non-loss years."""
    trig, loss = np.asarray(score_trig, bool), np.asarray(loss, bool)
    miss = float((loss & ~trig).sum() / max(loss.sum(), 1))
    fa = float((trig & ~loss).sum() / max((~loss).sum(), 1))
    return miss, fa, float(trig.mean())


def percentile_trigger(train, test):
    """Notebook 11 on a forward split. Per state, choose the index with the lowest pooled train miss rate under
    FA_CAP, using each county's OWN percentile threshold from the train years. Return a boolean pay flag for test."""
    q = 1 - PAY_RATE
    best = {}
    for state, g in train.groupby("state"):
        rows = []
        for c in INDEX_COLS:
            stress = SIGN[c] * g[c]
            thr = stress.groupby(g.county_fips).transform(lambda s: s.quantile(q))
            trig = stress >= thr
            rate = trig.groupby(g.county_fips).transform("mean")
            ok = (g.groupby("county_fips").year.transform("count") >= MIN_YEARS) & (rate <= MAX_TRIGGER_RATE)
            if ok.sum() == 0 or g.is_loss[ok].sum() == 0:
                continue
            m, fa, _ = miss_fa(trig[ok], g.is_loss[ok])
            rows.append((c, m, fa))
        eligible = [r for r in rows if r[2] <= FA_CAP] or rows
        best[state] = min(eligible, key=lambda r: (r[1], r[2]))[0] if eligible else INDEX_COLS[0]
    flag = pd.Series(False, index=test.index)
    for state, c in best.items():
        tr = train[train.state == state]
        thr = (SIGN[c] * tr[c]).groupby(tr.county_fips).quantile(q)
        te = test[test.state == state]
        flag[te.index] = (SIGN[c] * te[c]).values >= te.county_fips.map(thr).values
    return flag.fillna(False).astype(bool), best


# name: (family, estimator, param grid). Grids are small on purpose: with ~20 points per county, a large search
# mostly finds noise. ridge/logit are scaled inside a pipeline so the penalty treats every feature the same way.
def model_zoo():
    return {
        "ridge_regression": ("regression",
            make_pipeline(StandardScaler(), Ridge()), {"ridge__alpha": [1, 10, 100, 1000]}),
        "random_forest_reg": ("regression",
            RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=-1),
            {"max_depth": [3, 5, 8], "min_samples_leaf": [20, 50]}),
        "gradient_boosting_reg": ("regression",
            HistGradientBoostingRegressor(random_state=SEED),
            {"max_depth": [2, 3], "learning_rate": [0.03, 0.1], "max_iter": [100, 300], "min_samples_leaf": [20, 50]}),
        "logistic_regression": ("classification",
            make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), {"logisticregression__C": [0.01, 0.1, 1, 10]}),
        "random_forest_clf": ("classification",
            RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1, class_weight="balanced"),
            {"max_depth": [3, 5, 8], "min_samples_leaf": [20, 50]}),
        "gradient_boosting_clf": ("classification",
            HistGradientBoostingClassifier(random_state=SEED),
            {"max_depth": [2, 3], "learning_rate": [0.03, 0.1], "max_iter": [100, 300], "min_samples_leaf": [20, 50]}),
    }


def risk_score(family, est, X):
    """Bigger = riskier, for every model. Regressors predict pct_of_trend, so negate it."""
    return est.predict_proba(X)[:, 1] if family == "classification" else -est.predict(X)


def run_crop(df, crop):
    d = add_features(df[df.crop == crop].dropna(subset=INDEX_COLS + ["pct_of_trend"]).reset_index(drop=True))
    train = d[d.year.between(*TRAIN_YEARS)].reset_index(drop=True)
    test = d[d.year.between(*TEST_YEARS)].reset_index(drop=True)
    cv = GroupKFold(n_splits=4)                         # folds hold out whole years
    out, fitted = [], {}
    # --- baselines
    flag, best_idx = percentile_trigger(train, test)
    m, fa, pr = miss_fa(flag, test.is_loss)
    out.append(dict(crop=crop, model="percentile_trigger", family="rule", test_r2=None, test_auc=None, pay_rate=pr, miss_rate=m,
                    false_alarm_rate=fa, lift_vs_random=(1 - pr) - m, params=json.dumps(best_idx)))
    rng = np.random.default_rng(SEED)
    rflag = rng.random(len(test)) < pr                   # random trigger paying at the trigger's own realised rate
    m, fa, pr2 = miss_fa(rflag, test.is_loss)
    out.append(dict(crop=crop, model="random_trigger", family="rule", test_r2=None, test_auc=None, pay_rate=pr2, miss_rate=m,
                    false_alarm_rate=fa, lift_vs_random=(1 - pr2) - m, params="{}"))
    # --- fitted models
    for name, (family, est, grid) in model_zoo().items():
        y_tr = train.is_loss.astype(int) if family == "classification" else train.pct_of_trend
        scoring = "roc_auc" if family == "classification" else "r2"
        gs = GridSearchCV(est, grid, cv=cv, scoring=scoring, n_jobs=-1)
        gs.fit(train[FEATURES], y_tr, groups=train.year)
        best = gs.best_estimator_
        thr = np.quantile(risk_score(family, best, train[FEATURES]), 1 - PAY_RATE)   # threshold from TRAIN scores
        s_te = risk_score(family, best, test[FEATURES])
        m, fa, pr = miss_fa(s_te >= thr, test.is_loss)
        # Rate-matched view: pay in the same share of test rows as the percentile trigger did, taking the top-scored rows.
        # Ranking skill only; it uses test scores to set the cut, so it is a comparison aid, not a deployable rule.
        trig_pr = float(out[0]["pay_rate"])
        m_matched, _, _ = miss_fa(s_te >= np.quantile(s_te, 1 - trig_pr), test.is_loss)
        out.append(dict(crop=crop, model=name, family=family,
                        test_r2=float(r2_score(test.pct_of_trend, best.predict(test[FEATURES]))) if family == "regression" else None,
                        test_auc=float(roc_auc_score(test.is_loss.astype(int), s_te)),
                        pay_rate=pr, miss_rate=m, false_alarm_rate=fa, lift_vs_random=(1 - pr) - m,
                        params=json.dumps({k: (v if isinstance(v, (int, float, str)) else str(v)) for k, v in gs.best_params_.items()}),
                        cv_score=float(gs.best_score_), miss_at_trigger_pay_rate=m_matched))
        fitted[name] = (family, best)
    return pd.DataFrame(out), fitted, test


# TODO(human): decide how the "best model" per crop is chosen. See choose_best below.
def choose_best(results):
    """results: the DataFrame returned by run_crop for ONE crop (rows = models incl. the two baselines).
    Return the name of the model you would recommend. Placeholder rule: highest lift over random at the realised pay rate,
    among fitted models only. Replace it with your own rule (for example require the model to beat the percentile trigger,
    prefer simpler models on ties, or cap the false-alarm rate)."""
    fitted_only = results[results.family.isin(["regression", "classification"])]
    return fitted_only.sort_values("lift_vs_random", ascending=False).iloc[0].model

# COMMAND ----------

# Spark section: load the Gold tables for the Corn Belt and bring ~10k county-year rows to pandas.
from pyspark.sql import functions as F

CATALOG = spark.sql("SELECT current_catalog()").first()[0]
S = f"{CATALOG}.default"

w = spark.table(f"{S}.county_year_weather_features").select("county_fips", "year", "season_prcp_mm", "min_30d_prcp_mm", "days_tmax_gt30", "days_tmax_gt35")
dry = spark.table(f"{S}.county_year_dry_spell").select("county_fips", "year", "longest_dry_spell_days")
yt = spark.table(f"{S}.county_yield_trend").select("county_fips", "crop", "year", "pct_of_trend", "is_loss")
frame = (w.join(dry, ["county_fips", "year"]).join(yt, ["county_fips", "year"])
          .where(F.substring("county_fips", 1, 2).isin(CORN_BELT)))
pdf = frame.toPandas()
for c in INDEX_COLS + ["pct_of_trend"]:
    pdf[c] = pd.to_numeric(pdf[c])
pdf["year"] = pdf.year.astype(int)
pdf["is_loss"] = pdf.is_loss.astype(str).str.lower().eq("true")
print(pdf.groupby("crop").agg(rows=("year", "size"), counties=("county_fips", "nunique"), loss_share=("is_loss", "mean")).round(3))
assert len(pdf) > 1000, "too few rows: run notebooks 08, 09 and 10 first"
assert pdf.duplicated(["county_fips", "crop", "year"]).sum() == 0, "duplicate county-crop-year rows"

# COMMAND ----------

results, imps = [], []
for crop in sorted(pdf.crop.unique()):
    res, fitted, test = run_crop(pdf, crop)
    best_name = choose_best(res)
    res["recommended"] = res.model == best_name
    results.append(res)
    # permutation importance on the TEST years for the best classifier by AUC: what the model actually relies on
    clf = res[res.family == "classification"].sort_values("test_auc", ascending=False).iloc[0].model
    fam, est = fitted[clf]
    pi = permutation_importance(est, test[FEATURES], test.is_loss.astype(int), scoring="roc_auc", n_repeats=20, random_state=SEED)
    imps.append(pd.DataFrame({"crop": crop, "model": clf, "feature": FEATURES,
                              "auc_drop": pi.importances_mean, "auc_drop_sd": pi.importances_std}))
results = pd.concat(results, ignore_index=True)
imps = pd.concat(imps, ignore_index=True)
cols = ["crop", "model", "family", "test_r2", "test_auc", "pay_rate", "miss_rate", "false_alarm_rate", "lift_vs_random", "miss_at_trigger_pay_rate", "recommended", "params"]
print(results[cols].round(3).to_string(index=False))
print(imps.sort_values(["crop", "auc_drop"], ascending=[True, False]).groupby("crop").head(5).round(4).to_string(index=False))

# COMMAND ----------

# Checks. Not targets: they catch broken joins and leakage, not poor model skill.
assert set(results.model) >= {"percentile_trigger", "random_trigger", "ridge_regression", "logistic_regression"}
assert results.pay_rate.between(0, 1).all() and results.miss_rate.between(0, 1).all()
# A random trigger should miss about (1 - pay rate) of losses; far from that means the loss flag or split is wrong.
rnd = results[results.model == "random_trigger"]
assert ((rnd.miss_rate - (1 - rnd.pay_rate)).abs() < 0.15).all(), "random trigger not near 1 - pay rate"
# Training years must not overlap test years.
assert TRAIN_YEARS[1] < TEST_YEARS[0]
# Second-method check: recompute one fitted model's miss rate from first principles on one crop.
crop0 = sorted(pdf.crop.unique())[0]
res0, fit0, test0 = run_crop(pdf, crop0)
fam0, est0 = fit0["logistic_regression"]
d0 = add_features(pdf[pdf.crop == crop0].dropna(subset=INDEX_COLS + ["pct_of_trend"]).reset_index(drop=True))
tr0 = d0[d0.year.between(*TRAIN_YEARS)]
thr0 = np.quantile(est0.predict_proba(tr0[FEATURES])[:, 1], 1 - PAY_RATE)
te0 = d0[d0.year.between(*TEST_YEARS)]
trig0 = est0.predict_proba(te0[FEATURES])[:, 1] >= thr0
loss0 = te0.is_loss.values
manual_miss = float(((~trig0) & loss0).sum() / loss0.sum())
got = float(res0[res0.model == "logistic_regression"].miss_rate.iloc[0])
assert abs(manual_miss - got) < 1e-9, f"miss rate mismatch {manual_miss} vs {got}"
print("checks passed")

# COMMAND ----------

# Write Gold tables for the report and dashboard.
spark.createDataFrame(results[cols + ["cv_score"]].astype({"recommended": bool}).where(pd.notnull(results[cols + ["cv_score"]]), None)) \
    .write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{S}.ml_model_comparison")
spark.createDataFrame(imps).write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{S}.ml_feature_importance")
spark.table(f"{S}.ml_model_comparison").orderBy("crop", "miss_rate").show(30, truncate=False)
