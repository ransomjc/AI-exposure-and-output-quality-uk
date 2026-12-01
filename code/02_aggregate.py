"""Summarise model ratings by task, then roll tasks up the SOC 2020 hierarchy.

    python code/02_aggregate.py                 # round v2 -> data/tasks_scores.csv, data/occupations_soc2020.csv
    python code/02_aggregate.py --round v1 --out-dir output/v1

Task level: for each task and dimension, the median, mean and standard deviation of the
models' scores (five models in v2; in v1 Eloundou was scored by one model). Because the
Eloundou categories are not a ranking, Eloundou also gets: the share of models rating the
task exposed (score 1-3), whether a majority of models do (`eloundou_exposed`), and the
modal category (empty when two categories tie).

Occupation level: a Unit group's score is the mean of its tasks' medians. Each higher level
(Minor, Sub-Major, Major) is the unweighted mean of the groups directly below it. Means and
standard deviations are rounded to 2 decimal places at each level before rolling up, as in
the published tables. `*_sd` is the standard deviation across the tasks (Unit) or groups
(higher levels) being averaged; `*_model_sd` is the average disagreement between models,
i.e. the task-level standard deviation across models, rolled up in the same way.
`eloundou_share_exposed` is the share of tasks that a majority of models rate exposed,
rolled up in the same way.
"""
import argparse
from pathlib import Path

import pandas as pd

from common import DATA, DIMENSIONS, LEVELS, load_ratings, load_tasks

CODE_LEN = {'Major': 1, 'Sub-Major': 2, 'Minor': 3, 'Unit': 4}
TITLE_COL = {'Major': 'major_title', 'Sub-Major': 'sub_major_title',
             'Minor': 'minor_title', 'Unit': 'unit_title'}


def task_scores(ratings, tasks):
    """One row per task: median/mean/sd/n of model scores per dimension."""
    out = tasks[['task_id', 'soc2020_unit', 'unit_title', 'task']].copy()
    for dim in DIMENSIONS:
        wide = (ratings[ratings['dimension'] == dim]
                .pivot(index='task_id', columns='model_id', values='score')
                .astype(float).reindex(out['task_id']))
        out[f'{dim}_median'] = wide.median(axis=1).round(2).values
        out[f'{dim}_mean'] = wide.mean(axis=1).round(2).values
        out[f'{dim}_sd'] = wide.std(axis=1).round(2).values
        out[f'{dim}_n_models'] = wide.notna().sum(axis=1).values
        if dim == 'eloundou':
            exposed = (wide >= 1).astype(float).where(wide.notna()).mean(axis=1)
            out['eloundou_share_models_exposed'] = exposed.round(2).values
            out['eloundou_exposed'] = (exposed > 0.5).astype('Int64').where(exposed.notna()).values
            out['eloundou_mode'] = wide.apply(unique_mode, axis=1).astype('Int64').values
    return out


def unique_mode(row):
    counts = row.dropna().value_counts()
    if counts.empty or (len(counts) > 1 and counts.iloc[0] == counts.iloc[1]):
        return pd.NA
    return counts.index[0]


def roll_up(values, tasks):
    """Mean and SD of `values` (a per-task Series) at each SOC level, rolling up from Unit.

    Returns a DataFrame indexed by soc2020_code with columns mean, sd, n_subgroups."""
    df = pd.DataFrame({'code': tasks['soc2020_unit'].values, 'v': values.values}).dropna()
    frames = []
    for level in reversed(LEVELS):  # Unit, Minor, Sub-Major, Major
        df['code'] = df['code'].str[:CODE_LEN[level]]
        g = df.groupby('code')['v']
        stats = pd.DataFrame({'mean': g.mean().round(2), 'sd': g.std().round(2),
                              'n_subgroups': g.count()})
        frames.append(stats)
        df = stats['mean'].rename('v').reset_index()
    return pd.concat(frames)


def occupation_scores(ts, tasks):
    rows = []
    for level in LEVELS:
        codes = tasks['soc2020_unit'].str[:CODE_LEN[level]]
        g = tasks.assign(code=codes).groupby('code')
        rows.append(pd.DataFrame({'soc2020_code': g.size().index, 'level': level,
                                  'title': g[TITLE_COL[level]].first().values,
                                  'n_tasks': g.size().values}))
    occ = pd.concat(rows, ignore_index=True).set_index('soc2020_code')

    for dim in DIMENSIONS:
        r = roll_up(ts[f'{dim}_median'].astype(float), tasks)
        occ[f'{dim}_mean'] = r['mean']
        occ[f'{dim}_sd'] = r['sd']
        if dim == 'exposure':
            occ['n_subgroups'] = r['n_subgroups'].astype('Int64')
        occ[f'{dim}_model_sd'] = roll_up(ts[f'{dim}_sd'], tasks)['mean']
    # Eloundou's categories are not a ranking, so also report the share of tasks exposed.
    occ['eloundou_share_exposed'] = roll_up(ts['eloundou_exposed'].astype(float), tasks)['mean']

    occ.loc[occ['level'] == 'Unit', 'n_subgroups'] = pd.NA
    cols = ['level', 'title', 'n_subgroups', 'n_tasks']
    for dim in DIMENSIONS:
        cols += [f'{dim}_mean', f'{dim}_sd', f'{dim}_model_sd']
    cols.append('eloundou_share_exposed')
    # Sorting the codes as text gives hierarchical order: 1, 11, 111, 1111, 1112, ...
    return occ[cols].sort_index().reset_index()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--round', default='v2', help='Scoring round in ratings_raw_long.csv (default v2)')
    p.add_argument('--out-dir', default=str(DATA), help='Output folder (default data/)')
    args = p.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    tasks = load_tasks()
    ratings = load_ratings(args.round)
    if ratings.empty:
        raise SystemExit(f"No ratings for round '{args.round}'")

    ts = task_scores(ratings, tasks)
    ts.to_csv(out / 'tasks_scores.csv', index=False, encoding='utf-8')
    print(f"{out / 'tasks_scores.csv'}: {len(ts)} tasks")

    occ = occupation_scores(ts, tasks)
    occ.to_csv(out / 'occupations_soc2020.csv', index=False, encoding='utf-8')
    print(f"{out / 'occupations_soc2020.csv'}: {len(occ)} groups "
          f"{occ['level'].value_counts().reindex(LEVELS).to_dict()}")


if __name__ == '__main__':
    main()
