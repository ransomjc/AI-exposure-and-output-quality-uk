"""Attach occupation scores to published employment counts by region.

    python code/04_lfs_merge.py

Reads the Nomis download in data/employment_source/ (ONS Annual Population Survey,
"regional - occupation (SOC2020) by sex by employment type", all persons, Jul 2025-Jun 2026)
and data/occupations_soc2020.csv. Writes data/employment_regions_jun2026.csv: one row per
SOC 2020 group (all four levels, plus the all-occupation total) and region, with the
employment estimate, its 95% confidence interval and Nomis reliability flags, and the
group's exposure and MVO scores.

No microdata are used. To update for a later period, download the same Nomis table
(https://www.nomisweb.co.uk, dataset "annual population survey - regional - occupation
(SOC2020) by sex by employment type", count with confidence intervals, rows = occupation
at all levels, columns = regions) and pass it with --source.
"""
import argparse
import csv
import re
from pathlib import Path

import pandas as pd

from common import DATA, read_csv

SOURCE = DATA / 'employment_source' / 'nomis_aps_regional_soc2020_jul2025_jun2026.csv'
OUT = DATA / 'employment_regions_jun2026.csv'
LEVEL = {1: 'Major', 2: 'Sub-Major', 3: 'Minor', 4: 'Unit'}
# Nomis shorthand: '!' estimate unavailable (sample 0-2, or disclosive);
# '*' estimate unreliable (sample 3-9); '~' estimate is less than 500.
FLAGS = {'!', '*', '~'}


def parse_nomis(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    header_i = next(i for i, r in enumerate(rows) if r and r[0].startswith('Occupation'))
    header = rows[header_i]
    regions = header[1::2]
    records = []
    for r in rows[header_i + 1:]:
        if not r or not r[0].strip():
            if records:
                break  # end of the table; notes follow
            continue
        label = r[0].strip()
        m = re.match(r'^(\d{1,4})\s*:\s*(.*)$', label)
        code, title = (m.group(1), m.group(2)) if m else ('Total', 'All occupations')
        for region, est, ci in zip(regions, r[1::2], r[2::2]):
            flags = ''.join(sorted({v for v in (est, ci) if v in FLAGS}))
            records.append({
                'soc2020_code': code,
                'level': LEVEL.get(len(code), 'All'),
                'nomis_title': title,
                'region': region,
                'employment': pd.to_numeric(est, errors='coerce'),
                'ci95': pd.to_numeric(ci, errors='coerce'),
                'nomis_flag': flags,
            })
    df = pd.DataFrame(records)
    df['employment'] = df['employment'].astype('Int64')
    df['ci95'] = df['ci95'].astype('Int64')
    return df


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--source', default=str(SOURCE), help='Nomis CSV download')
    p.add_argument('--out', default=str(OUT))
    args = p.parse_args()

    emp = parse_nomis(Path(args.source))
    occ = read_csv(DATA / 'occupations_soc2020.csv')[
        ['soc2020_code', 'title', 'exposure_mean', 'mvo_mean', 'eloundou_mean',
         'eloundou_share_exposed']]
    df = emp.merge(occ, on='soc2020_code', how='left')

    unmatched = df[(df['level'] != 'All') & df['exposure_mean'].isna()]['soc2020_code'].unique()
    if len(unmatched):
        print(f"Warning: {len(unmatched)} SOC codes have no scores: {list(unmatched)}")
    df['title'] = df['title'].fillna(df['nomis_title'])
    cols = ['soc2020_code', 'level', 'title', 'region', 'employment', 'ci95', 'nomis_flag',
            'exposure_mean', 'mvo_mean', 'eloundou_mean', 'eloundou_share_exposed']
    df[cols].to_csv(args.out, index=False, encoding='utf-8')

    print(f"{args.out}: {len(df)} rows, {df['soc2020_code'].nunique()} SOC groups x "
          f"{df['region'].nunique()} regions; {df['employment'].isna().sum()} suppressed estimates")


if __name__ == '__main__':
    main()
