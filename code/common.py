"""Paths and helpers shared by the scripts in code/."""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
PROMPTS = ROOT / 'prompts'

DIMENSIONS = ['exposure', 'mvo', 'eloundou']
PANEL_DIMENSIONS = ['exposure', 'mvo']  # scored by a panel of models; eloundou by one model
VALID_SCORES = (0, 1, 2, 3)
LEVELS = ['Major', 'Sub-Major', 'Minor', 'Unit']

# Accepts "2", "2.0", "[2]", "**2**", "2/3", "2 (usable)"; anything else (e.g. "2.5", "4")
# is treated as a parse failure and stored as missing.
_SCORE_RE = re.compile(r'^[\s*\[(]*([0-3])(?:\.0+)?\.?[\s*\])]*(?:/\s*3)?(?:\s*[-–(].*)?$')


def clean_score(value):
    """Normalise a model's Score text to 0-3, or None if it is not a valid score."""
    m = _SCORE_RE.match(str(value or '').strip())
    return int(m.group(1)) if m else None


def read_csv(path):
    """Read a release CSV with SOC codes and task IDs kept as text."""
    return pd.read_csv(path, dtype={'soc2020_unit': str, 'soc2020_minor': str,
                                    'soc2020_sub_major': str, 'soc2020_major': str,
                                    'soc2020_code': str}, encoding='utf-8')


def load_tasks():
    return read_csv(DATA / 'tasks_source.csv')


def load_ratings(round_=None):
    df = read_csv(DATA / 'ratings_raw_long.csv')
    df['score'] = df['score'].astype('Int64')
    return df if round_ is None else df[df['round'] == round_].copy()
