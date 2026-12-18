# AI exposure and Minimum Viable Output (MVO) scores for UK occupations (SOC 2020)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24726251.svg)](https://doi.org/10.5281/zenodo.24726251)

James Ransom and Richard Whittle, University of Salford

This dataset scores every task in the UK Standard Occupational Classification 2020 (SOC 2020) on two dimensions of generative-AI exposure:

- **Exposure:** how much generative AI could reduce the time a worker spends on the task.
- **Minimum Viable Output (MVO):** whether generative AI can independently produce an output that the task's intended recipient would accept.

Each of the 2,647 tasks in the 412 SOC 2020 unit groups is rated 0–3 by a panel of five large language models (LLMs). The ratings are then aggregated to occupations at every SOC level. The same panel also rates each task on the rubric of Eloundou et al. (2023), as a benchmark for comparison.

The release includes every individual model rating and written justification from two scoring rounds (March 2026 and November 2026), and from an exposure-only pilot round (October 2025). It also includes the prompts, the code, and employment counts by occupation and region from the ONS Annual Population Survey.

The method and results are described in the working paper: Ransom, J. and Whittle, R., *A Framework for Assessing AI Exposure and Output Quality Across UK Occupations and Regions*, SSRN, [doi:10.2139/ssrn.6460768](https://dx.doi.org/10.2139/ssrn.6460768).

## Which file do I need?

| If you want… | Use |
|---|---|
| Scores for each occupation | `data/occupations_soc2020.csv` |
| Scores for each task | `data/tasks_scores.csv` |
| Every model's rating, to study agreement or re-aggregate | `data/ratings_raw_long.csv` (+ `data/models.csv`) |
| The models' written reasons | `data/justifications.jsonl` |
| Employment by occupation and region, with scores | `data/employment_regions_jun2026.csv` |
| The scores as released in March 2026 | `data/v1_march2026/` |
| How much the scores depend on the choice of models | `data/validation/leave_one_out.csv` |

Every variable is defined in [`codebook/data_dictionary.md`](codebook/data_dictionary.md).

## Repository layout

```
README.md                         this file
CHANGELOG.md                      release history
CITATION.cff                      citation metadata
LICENSE                           CC BY 4.0 (data, prompts, documentation)
LICENSE-CODE                      MIT (code/)
data/
  occupations_soc2020.csv         551 SOC groups (9 Major, 26 Sub-Major, 104 Minor, 412 Unit), v2 scores
  tasks_scores.csv                2,647 tasks, v2 scores (median, mean, SD across models)
  ratings_raw_long.csv            76,763 ratings: task x round x dimension x model
  justifications.jsonl            the models' written answers, same rows as above
  models.csv                      model IDs, dates and request settings
  tasks_source.csv                SOC 2020 task text and codes (the scoring input)
  employment_regions_jun2026.csv  APS employment by SOC group and region, with scores
  employment_source/              the Nomis download used for the employment table
  validation/                     inter-model agreement, cross-measure correlations, v1-v2 stability,
                                  leave-one-model-out sensitivity (v2)
  v1_march2026/                   the March 2026 release, unchanged
codebook/
  data_dictionary.md              variable definitions, scales, aggregation
prompts/
  exposure_prompt.md              the exact prompt templates sent to the models
  mvo_prompt.md
  eloundou_rubric_README.md       sources and adaptations for the Eloundou benchmark prompt
code/
  01_score_tasks.py               score tasks via OpenRouter
  02_aggregate.py                 ratings -> task scores -> occupation scores
  03_validation.py                inter-model agreement, v1-v2 stability
  04_lfs_merge.py                 attach scores to Nomis employment counts
  common.py, config.yaml, requirements.txt
```

## Method in brief

1. **Tasks.** The 2,647 task statements listed for the 412 unit groups in ONS SOC 2020 Volume 1 (`data/tasks_source.csv`).
2. **Prompts.** Each task is sent with its unit group title, using the templates in `prompts/`. The prompts are part of the measurement instrument. They are the exact text sent, so read the raw files: GitHub renders the `~` marks around percentages in `exposure_prompt.md` as strikethrough. Each prompt is sent as a single user message with no system prompt. The model replies in a fixed format (for MVO: output, recipient, score, justification). The Eloundou benchmark prompt is adapted from Eloundou et al. and is not redistributed here. [`prompts/eloundou_rubric_README.md`](prompts/eloundou_rubric_README.md) gives the sources, the changes made, and where to find the wording used (Appendix A of the working paper).
3. **Models.** Each dimension is rated by a panel of five models from different developers, accessed through OpenRouter. In v1 the Eloundou benchmark was rated by one model. Because the Eloundou categories are not a ranking, the share of tasks that a majority of models rate exposed is also reported. Model IDs, dates and settings are in `data/models.csv`.
4. **Task scores.** The task score is the median of the five models' scores.
5. **Occupation scores.** A unit group's score is the unweighted mean of its tasks' scores. Higher SOC levels are unweighted means of the groups below. See the data dictionary for details.

### Scoring rounds

| Round | Date | Panel |
|---|---|---|
| v0 (pilot) | 2 October 2025 | Exposure only: Gemini 2.5 Flash, DeepSeek V3.1 Terminus, GPT-5 mini |
| v1 | February–March 2026 | Qwen 3.5 Flash, Gemini 3.1 Flash Lite, GPT-5.4, DeepSeek V3.2, Claude Haiku 4.5 |
| v2 | November–December 2026 | Gemini 4 Carbon, DeepSeek V4 Pro, Claude Sonnet 5.5, GPT-6.1 Terra, Mistral Medium 3.5 |

The prompts were identical in v1 and v2, and the pilot used the same exposure prompt and task list. The headline files use v2. v1 is kept so that results in the March 2026 working paper can be reproduced, and so that stability across model generations can be measured. The v0 pilot scored exposure only, with three models; its ratings and justifications are in the same long files, and its inter-model agreement is in `agreement_summary.csv` and `agreement_pairwise.csv`.

### Agreement and stability (from `data/validation/`)

| | Krippendorff's α (ordinal), v1 | α, v2 | v1–v2 correlation, tasks | v1–v2 correlation, unit groups |
|---|---|---|---|---|
| Exposure | 0.69 | 0.64 | 0.83 | 0.94 |
| MVO | 0.76 | 0.77 | 0.89 | 0.95 |
| Eloundou | – | 0.62 | 0.75 | 0.89 |

Eloundou in v1 was rated by one model, so it has no v1 agreement figure, and its v1–v2 correlations compare one model with the v2 panel median. The Eloundou categories are nominal, so ordinal α is only indicative: nominal α is 0.47, and α for the split between exposed and not exposed is 0.67. DeepSeek V4 Pro is the least consistent with the other models on this rubric (it rates many tasks 1, direct LLM exposure, where the others rate 0 or 2). See `agreement_summary.csv` and `agreement_pairwise.csv`.

The two panels rank occupations very similarly. The level of exposure fell between rounds: the mean task median was 1.29 in v1 and 1.05 in v2. MVO barely changed (1.00 and 0.96). Absolute exposure levels therefore depend on the panel, and rankings are more robust than levels.

The three measures agree more closely in v2 than in v1. The Unit-group correlations are 0.93 for exposure with MVO, 0.86 for Eloundou with exposure and 0.89 for Eloundou with MVO (`measure_correlations.csv`).

## Reproducing the results

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r code/requirements.txt

python code/02_aggregate.py       # data/ratings_raw_long.csv -> tasks_scores.csv, occupations_soc2020.csv
python code/03_validation.py      # -> data/validation/ (all files except leave_one_out.csv, which comes from the analysis code)
python code/04_lfs_merge.py       # -> employment_regions_jun2026.csv
```

These three steps run offline from the files in `data/` and reproduce the released tables exactly. `python code/02_aggregate.py --round v1 --out-dir output/v1` rebuilds the v1 tables from the raw ratings. These match the March 2026 files except for one out-of-range rating, which is now treated as missing (see `CHANGELOG.md`).

To score tasks again, set an OpenRouter API key and run `01_score_tasks.py`. This incurs API costs. Models are retired over time and outputs vary between calls, so a new run will not match the released ratings exactly.

```bash
export OPENROUTER_API_KEY=...
python code/01_score_tasks.py --dimension mvo --rows 10      # test on 10 tasks per model
```

Models and settings are set in `code/config.yaml`. The output in `output/` has the same layout as `data/ratings_raw_long.csv`.

## Sources and licences

- **Data, prompts and documentation:** [Creative Commons Attribution 4.0](LICENSE) (CC BY 4.0).
- **Code in `code/`:** [MIT licence](LICENSE-CODE).
- **SOC 2020 task statements, codes and titles:** from the Office for National Statistics, *SOC 2020 Volume 1: structure and descriptions of unit groups*. They contain public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- **Employment counts:** ONS Annual Population Survey, from Nomis (downloaded 20 November 2026), © Crown copyright, under the Open Government Licence v3.0. No survey microdata are included.
- **Eloundou benchmark:** the rubric is adapted from Eloundou, T., Manning, S., Mishkin, P. and Rock, D. (2023), *GPTs are GPTs: An early look at the labor market impact potential of large language models*, arXiv:2303.10130, and (2024) *Science* 384(6702), 1306–1308. The rubric text is not included and is not covered by this repository's licence. See `prompts/eloundou_rubric_README.md`.
- **Model outputs:** the ratings and justifications were generated by the models listed in `data/models.csv`, through OpenRouter.

## Citation

Please cite the dataset using its Zenodo DOI:

> Ransom, J. and Whittle, R. (2026). *AI exposure and Minimum Viable Output (MVO) scores for UK occupations (SOC 2020)* (Version 2.1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24726251

This DOI always resolves to the latest version. To cite version 2.1.0 specifically, use [10.5281/zenodo.XXXXXXXX](https://doi.org/10.5281/zenodo.XXXXXXXX) <!-- TODO: version DOI from Zenodo after release -->. Version 2.0.0 is [10.5281/zenodo.24726252](https://doi.org/10.5281/zenodo.24726252). GitHub's "Cite this repository" button uses `CITATION.cff`.

## Contact

James Ransom, University of Salford ([ORCID 0000-0002-3377-5414](https://orcid.org/0000-0002-3377-5414))
