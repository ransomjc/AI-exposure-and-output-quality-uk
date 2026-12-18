"""Inter-model agreement within each round (v0, v1, v2), and stability between rounds (v1 -> v2).

    python code/03_validation.py

Reads data/ratings_raw_long.csv and data/tasks_source.csv. Writes to data/validation/:

agreement_summary.csv   per round x dimension rated by more than one model: Krippendorff's
                        alpha (nominal, ordinal and interval; for Eloundou also on the
                        exposed / not exposed split), mean pairwise kappa (unweighted and
                        quadratic-weighted) and Spearman correlation, share of tasks where
                        all models agree, mean task-level SD across models
agreement_pairwise.csv  the same pairwise statistics for every pair of models
measure_correlations.csv  per round, correlations between the three measures (exposure, MVO,
                        Eloundou) at task level (task medians) and Unit-group level (mean of
                        task medians): Pearson and Spearman. Rounds that scored only one
                        measure (v0: exposure only) are skipped
round_stability.csv     v1 vs v2 per dimension, at task level (task medians) and Unit-group
                        level (mean of task medians): Pearson and Spearman correlation, mean
                        difference (v2 - v1), and, at task level, exact agreement and
                        agreement within one point. v1 Eloundou was scored by one model
                        (Gemini 3.1 Flash Lite), so Eloundou is also compared with v2's
                        Gemini model alone ('eloundou_gemini')

leave_one_out.csv in the same folder is not written by this script: it was computed from the
v2 ratings in the analysis repository (each v2 model left out in turn, and mean vs median).
"""
from itertools import combinations

import numpy as np
import pandas as pd

from common import DATA, DIMENSIONS, VALID_SCORES, load_ratings, load_tasks

V2_GEMINI = 'google/gemini-4-carbon'

OUT = DATA / 'validation'


def krippendorff_alpha(wide, metric='ordinal', cats=VALID_SCORES):
    """Krippendorff's alpha for a tasks x raters table of scores (missing allowed)."""
    cats = np.array(cats)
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
    if metric == 'nominal':
        delta = (cats[:, None] != cats[None, :]).astype(float)
    elif metric == 'interval':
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


def weighted_kappa(a, b, weights='quadratic'):
    """Cohen's kappa for two 0-3 rating vectors, quadratic-weighted or unweighted (None)."""
    k = len(VALID_SCORES)
    obs = pd.crosstab(a, b).reindex(index=VALID_SCORES, columns=VALID_SCORES, fill_value=0).to_numpy(float)
    obs = obs / obs.sum()
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    if weights == 'quadratic':
        w = (np.subtract.outer(np.arange(k), np.arange(k)) ** 2) / (k - 1) ** 2
    else:
        w = 1 - np.eye(k)
    return 1 - (w * obs).sum() / (w * exp).sum()


def wide_scores(ratings, rnd, dim):
    sub = ratings[(ratings['round'] == rnd) & (ratings['dimension'] == dim)]
    return sub.pivot(index='task_id', columns='model_id', values='score').astype(float)


def agreement(ratings):
    summary, pairwise = [], []
    for rnd in sorted(ratings['round'].unique()):
        for dim in DIMENSIONS:
            w = wide_scores(ratings, rnd, dim)
            if w.shape[1] < 2:
                continue
            pairs = []
            for a, b in combinations(w.columns, 2):
                both = w[[a, b]].dropna()
                pairs.append({
                    'round': rnd, 'dimension': dim, 'model_a': a, 'model_b': b,
                    'n_tasks': len(both),
                    'kappa': weighted_kappa(both[a].astype(int), both[b].astype(int), None),
                    'weighted_kappa': weighted_kappa(both[a].astype(int), both[b].astype(int)),
                    'spearman': both[a].corr(both[b], method='spearman'),
                    'exact_agreement': (both[a] == both[b]).mean(),
                })
            pairs = pd.DataFrame(pairs)
            pairwise.append(pairs)
            complete = w.dropna()
            summary.append({
                'round': rnd, 'dimension': dim, 'n_models': w.shape[1], 'n_tasks': len(w),
                'alpha_nominal': krippendorff_alpha(w, 'nominal'),
                'alpha_ordinal': krippendorff_alpha(w, 'ordinal'),
                'alpha_interval': krippendorff_alpha(w, 'interval'),
                'alpha_exposed': (krippendorff_alpha((w >= 1).astype(float).where(w.notna()),
                                                     'nominal', cats=(0, 1))
                                  if dim == 'eloundou' else np.nan),
                'mean_kappa': pairs['kappa'].mean(),
                'mean_weighted_kappa': pairs['weighted_kappa'].mean(),
                'mean_spearman': pairs['spearman'].mean(),
                'all_models_agree': (complete.nunique(axis=1) == 1).mean(),
                'mean_task_sd': w.std(axis=1).mean(),
            })
    return pd.DataFrame(summary), pd.concat(pairwise, ignore_index=True)


def task_values(ratings, rnd, dim, model=None):
    """Per-task score for a round: median across models, or one model's score."""
    w = wide_scores(ratings, rnd, dim)
    return w[model] if model else w.median(axis=1)


def measure_correlations(ratings, tasks):
    units = tasks.set_index('task_id')['soc2020_unit']
    rows = []
    for rnd in sorted(ratings['round'].unique()):
        dims = [d for d in DIMENSIONS if ((ratings['round'] == rnd) & (ratings['dimension'] == d)).any()]
        task = pd.DataFrame({dim: task_values(ratings, rnd, dim) for dim in dims})
        unit = task.groupby(units).mean()
        for level, df in [('task', task), ('unit', unit)]:
            for a, b in combinations(dims, 2):  # skips rounds with one measure (v0: exposure only)
                both = df[[a, b]].dropna()
                rows.append({'round': rnd, 'level': level, 'measure_a': a, 'measure_b': b,
                             'n': len(both), 'pearson': both[a].corr(both[b]),
                             'spearman': both[a].corr(both[b], method='spearman')})
    return pd.DataFrame(rows)


def stability(ratings, tasks):
    units = tasks.set_index('task_id')['soc2020_unit']
    rows = []
    for label, dim, v2_model in [(d, d, None) for d in DIMENSIONS] + [('eloundou_gemini', 'eloundou', V2_GEMINI)]:
        task = pd.DataFrame({'v1': task_values(ratings, 'v1', dim),
                             'v2': task_values(ratings, 'v2', dim, v2_model)})
        unit = task.groupby(units).mean()
        for level, df in [('task', task), ('unit', unit)]:
            df = df.dropna()
            row = {'dimension': label, 'level': level, 'n': len(df),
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
