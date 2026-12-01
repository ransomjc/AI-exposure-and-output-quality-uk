"""Inter-model agreement within each round, and stability between rounds (v1 -> v2).

    python code/03_validation.py

Reads data/ratings_raw_long.csv and data/tasks_source.csv. Writes to data/validation/:

agreement_summary.csv   per round x dimension (panel dimensions only): Krippendorff's alpha
                        (ordinal and interval), mean pairwise quadratic-weighted kappa and
                        Spearman correlation, share of tasks where all models agree, mean
                        task-level SD across models
agreement_pairwise.csv  the same pairwise statistics for every pair of models
measure_correlations.csv  per round, correlations between the three measures (exposure, MVO,
                        Eloundou) at task level (task medians; Eloundou score) and Unit-group
                        level (mean of task scores): Pearson and Spearman
round_stability.csv     v1 vs v2 per dimension, at task level (task medians; the single
                        model's score for Eloundou) and Unit-group level (mean of task scores):
                        Pearson and Spearman correlation, mean difference (v2 - v1), and,
                        at task level, exact agreement and agreement within one point
"""
from itertools import combinations

import numpy as np
import pandas as pd

from common import DATA, DIMENSIONS, PANEL_DIMENSIONS, VALID_SCORES, load_ratings, load_tasks

OUT = DATA / 'validation'


def krippendorff_alpha(wide, metric='ordinal'):
    """Krippendorff's alpha for a tasks x raters table of 0-3 scores (missing allowed)."""
    cats = np.array(VALID_SCORES)
    k = len(cats)
    o = np.zeros((k, k))  # coincidence matrix
    for row in wide.to_numpy(dtype=float):
        vals = row[~np.isnan(row)].astype(int)
        m = len(vals)
        if m < 2:
            continue
        counts = np.bincount(vals, minlength=k)
        o += (np.outer(counts, counts) - np.diag(counts)) / (m - 1)
    n_c = o.sum(axis=1)
    n = n_c.sum()
    if metric == 'interval':
        delta = (cats[:, None] - cats[None, :]) ** 2
    else:  # ordinal
        cum = np.cumsum(n_c)
        delta = np.zeros((k, k))
        for c in range(k):
            for d in range(k):
                lo, hi = min(c, d), max(c, d)
                delta[c, d] = (cum[hi] - (cum[lo - 1] if lo else 0) - (n_c[c] + n_c[d]) / 2) ** 2
    observed = (o * delta).sum()
    expected = (np.outer(n_c, n_c) * delta).sum() / (n - 1)
    return 1 - observed / expected


def weighted_kappa(a, b):
    """Cohen's kappa with quadratic weights for two 0-3 rating vectors."""
    k = len(VALID_SCORES)
    obs = pd.crosstab(a, b).reindex(index=VALID_SCORES, columns=VALID_SCORES, fill_value=0).to_numpy(float)
    obs = obs / obs.sum()
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    w = (np.subtract.outer(np.arange(k), np.arange(k)) ** 2) / (k - 1) ** 2
    return 1 - (w * obs).sum() / (w * exp).sum()


def wide_scores(ratings, rnd, dim):
    sub = ratings[(ratings['round'] == rnd) & (ratings['dimension'] == dim)]
    return sub.pivot(index='task_id', columns='model_id', values='score').astype(float)


def agreement(ratings):
    summary, pairwise = [], []
    for rnd in sorted(ratings['round'].unique()):
        for dim in PANEL_DIMENSIONS:
            w = wide_scores(ratings, rnd, dim)
            pairs = []
            for a, b in combinations(w.columns, 2):
                both = w[[a, b]].dropna()
                pairs.append({
                    'round': rnd, 'dimension': dim, 'model_a': a, 'model_b': b,
                    'n_tasks': len(both),
                    'weighted_kappa': weighted_kappa(both[a].astype(int), both[b].astype(int)),
                    'spearman': both[a].corr(both[b], method='spearman'),
                    'exact_agreement': (both[a] == both[b]).mean(),
                })
            pairs = pd.DataFrame(pairs)
            pairwise.append(pairs)
            complete = w.dropna()
            summary.append({
                'round': rnd, 'dimension': dim, 'n_models': w.shape[1], 'n_tasks': len(w),
                'alpha_ordinal': krippendorff_alpha(w, 'ordinal'),
                'alpha_interval': krippendorff_alpha(w, 'interval'),
                'mean_weighted_kappa': pairs['weighted_kappa'].mean(),
                'mean_spearman': pairs['spearman'].mean(),
                'all_models_agree': (complete.nunique(axis=1) == 1).mean(),
                'mean_task_sd': w.std(axis=1).mean(),
            })
    return pd.DataFrame(summary), pd.concat(pairwise, ignore_index=True)


def task_values(ratings, rnd, dim):
    """Per-task score for a round: median across models (one model for Eloundou)."""
    return wide_scores(ratings, rnd, dim).median(axis=1)


def measure_correlations(ratings, tasks):
    units = tasks.set_index('task_id')['soc2020_unit']
    rows = []
    for rnd in sorted(ratings['round'].unique()):
        task = pd.DataFrame({dim: task_values(ratings, rnd, dim) for dim in DIMENSIONS})
        unit = task.groupby(units).mean()
        for level, df in [('task', task), ('unit', unit)]:
            for a, b in combinations(DIMENSIONS, 2):
                both = df[[a, b]].dropna()
                rows.append({'round': rnd, 'level': level, 'measure_a': a, 'measure_b': b,
                             'n': len(both), 'pearson': both[a].corr(both[b]),
                             'spearman': both[a].corr(both[b], method='spearman')})
    return pd.DataFrame(rows)


def stability(ratings, tasks):
    units = tasks.set_index('task_id')['soc2020_unit']
    rows = []
    for dim in DIMENSIONS:
        task = pd.DataFrame({rnd: task_values(ratings, rnd, dim) for rnd in ('v1', 'v2')})
        unit = task.groupby(units).mean()
        for level, df in [('task', task), ('unit', unit)]:
            df = df.dropna()
            row = {'dimension': dim, 'level': level, 'n': len(df),
                   'pearson': df['v1'].corr(df['v2']),
                   'spearman': df['v1'].corr(df['v2'], method='spearman'),
                   'mean_v1': df['v1'].mean(), 'mean_v2': df['v2'].mean(),
                   'mean_difference': (df['v2'] - df['v1']).mean()}
            if level == 'task':
                diff = (df['v2'] - df['v1']).abs()
                row['exact_agreement'] = (diff == 0).mean()
                row['within_one'] = (diff <= 1).mean()
            rows.append(row)
    return pd.DataFrame(rows)


def main():
    ratings = load_ratings()
    tasks = load_tasks()
    OUT.mkdir(exist_ok=True)

    summary, pairwise = agreement(ratings)
    stab = stability(ratings, tasks)
    corr = measure_correlations(ratings, tasks)
    for name, df in [('agreement_summary', summary), ('agreement_pairwise', pairwise),
                     ('measure_correlations', corr), ('round_stability', stab)]:
        df.round(3).to_csv(OUT / f'{name}.csv', index=False, encoding='utf-8')
        print(f"\n{name}.csv\n{df.round(3).to_string(index=False)}")


if __name__ == '__main__':
    main()
