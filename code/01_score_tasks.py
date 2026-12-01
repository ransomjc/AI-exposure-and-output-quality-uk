"""Score SOC 2020 tasks with LLMs via OpenRouter, one request per task and model.

    export OPENROUTER_API_KEY=...
    python code/01_score_tasks.py --dimension mvo --rows 10          # test on 10 tasks per model
    python code/01_score_tasks.py --dimension mvo                    # all tasks, all models
    python code/01_score_tasks.py --dimension exposure --model deepseek/deepseek-v4-pro

Models, prompts and request settings come from code/config.yaml. Each prompt in prompts/
is filled with the task text ({task}) and the SOC unit group title ({job_title}) and sent
as a single user message. The model's reply is parsed into the fields listed in the config
(e.g. Output, Recipient, Score, Justification); a Score that is not a whole number 0-3 is
stored as missing.

Writes output/ratings_<round>_<dimension>.csv with the same columns as
data/ratings_raw_long.csv plus the text fields. Tasks already scored by a model are skipped,
so an interrupted run can be restarted.

Most v2 ratings were collected through OpenRouter's Batch API, which takes the same request
bodies at about half the price; this script sends them in real time.
"""
import argparse
import asyncio
import os
import re
from pathlib import Path

import aiohttp
import pandas as pd
import yaml

from common import ROOT, clean_score, load_tasks

OPENROUTER_URL = 'https://openrouter.ai/api/v1/chat/completions'
OUT_DIR = ROOT / 'output'
_KEY_RE = re.compile(r'^[\s*_#>-]*([A-Za-z][A-Za-z ]*?)[\s*_]*:[\s*_]*(.*)$')


def parse_response(text, fields):
    """Parse 'Key: value' lines into a dict of the expected fields.

    Markdown bold and bullets are tolerated. A line that does not start with an expected
    key is appended to the previous field, so multi-line answers are kept."""
    wanted = {f.lower(): f for f in fields}
    result, current = {}, None
    for line in (text or '').strip().split('\n'):
        m = _KEY_RE.match(line)
        if m and m.group(1).strip().lower() in wanted:
            current = wanted[m.group(1).strip().lower()]
            result[current] = m.group(2).strip().rstrip('*_').strip()
        elif current and line.strip():
            result[current] = f"{result[current]} {line.strip()}"
    return result


def request_body(cfg, model_id, prompt_text):
    body = {'model': model_id, 'messages': [{'role': 'user', 'content': prompt_text}]}
    reasoning = (cfg.get('reasoning_overrides') or {}).get(model_id, cfg.get('reasoning'))
    if reasoning:
        body['reasoning'] = reasoning
    if cfg.get('max_tokens'):
        body['max_tokens'] = cfg['max_tokens']
    return body


async def score_model(cfg, dim, model_id, todo, api_key):
    dcfg = cfg['dimensions'][dim]
    template = (ROOT / dcfg['prompt']).read_text(encoding='utf-8')
    fields = dcfg['fields']
    semaphore = asyncio.Semaphore(cfg.get('max_concurrent_requests', 20))
    headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}

    async def one(session, task):
        prompt_text = template.format(task=task.task, job_title=task.unit_title)
        async with semaphore:
            try:
                async with session.post(OPENROUTER_URL, headers=headers,
                                        json=request_body(cfg, model_id, prompt_text)) as resp:
                    resp.raise_for_status()
                    content = (await resp.json())['choices'][0]['message']['content']
            except Exception as e:  # keep going; the task stays unscored and is retried next run
                print(f"  {model_id} {task.task_id}: {e}")
                return None
        parsed = parse_response(content, fields)
        row = {'task_id': task.task_id, 'soc2020_unit': task.soc2020_unit, 'round': cfg['round'],
               'dimension': dim, 'model_id': model_id, 'score': clean_score(parsed.get('Score'))}
        row.update({f.lower(): parsed.get(f, '') for f in fields if f != 'Score'})
        return row

    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*(one(session, t) for t in todo.itertuples()))
    return [r for r in results if r]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--dimension', required=True, choices=['exposure', 'mvo', 'eloundou'])
    p.add_argument('--model', help='One model ID from the config (default: all for this dimension)')
    p.add_argument('--rows', type=int, help='Score at most this many unscored tasks per model')
    p.add_argument('--config', default=str(Path(__file__).with_name('config.yaml')))
    args = p.parse_args()

    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        raise SystemExit('Set the OPENROUTER_API_KEY environment variable.')
    with open(args.config) as f:
        cfg = yaml.safe_load(f)
    models = cfg['dimensions'][args.dimension]['models']
    if args.model:
        if args.model not in models:
            raise SystemExit(f"{args.model} is not configured for {args.dimension}: {models}")
        models = [args.model]
    prompt_file = ROOT / cfg['dimensions'][args.dimension]['prompt']
    if not prompt_file.exists():
        raise SystemExit(f"Prompt file {prompt_file.relative_to(ROOT)} not found. The Eloundou rubric is "
                         "not distributed: see prompts/eloundou_rubric_README.md to recreate it.")

    OUT_DIR.mkdir(exist_ok=True)
    out = OUT_DIR / f"ratings_{cfg['round']}_{args.dimension}.csv"
    done = pd.read_csv(out, dtype=str) if out.exists() else pd.DataFrame(columns=['task_id', 'model_id', 'score'])
    tasks = load_tasks()

    for model_id in models:
        scored = set(done.loc[(done['model_id'] == model_id) & done['score'].notna(), 'task_id'])
        todo = tasks[~tasks['task_id'].isin(scored)]
        if args.rows:
            todo = todo.head(args.rows)
        if todo.empty:
            print(f"{model_id}: nothing to score")
            continue
        print(f"{model_id}: scoring {len(todo)} tasks")
        rows = pd.DataFrame(asyncio.run(score_model(cfg, args.dimension, model_id, todo, api_key)))
        if rows.empty:
            continue
        # Replace any earlier unscored attempts for these tasks, then save.
        keep = ~((done['model_id'] == model_id) & done['task_id'].isin(rows['task_id']))
        done = pd.concat([done[keep], rows.astype({'score': 'Int64'}).astype(str)], ignore_index=True)
        done = done.replace({'<NA>': pd.NA})
        first = ['task_id', 'soc2020_unit', 'round', 'dimension', 'model_id', 'score']
        done = done[first + [c for c in done.columns if c not in first]]
        done.to_csv(out, index=False, encoding='utf-8')
        print(f"  {rows['score'].notna().sum()} scored, {rows['score'].isna().sum()} unparsed -> {out}")


if __name__ == '__main__':
    main()
