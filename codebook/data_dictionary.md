# Data dictionary

All files are UTF-8 CSV with a header row, except `justifications.jsonl` (one JSON object per line). SOC codes and task IDs are text: read them as strings so that software does not reformat them. Missing values are empty cells.

## Scales

Each task is rated 0–3 on each dimension. The full exposure and MVO prompts, with examples, are in `prompts/`.

**Exposure** (`prompts/exposure_prompt.md`): how much generative AI could reduce the time an average worker spends on the task.

| Score | Meaning |
|---|---|
| 0 | Very low exposure: reduces time by less than about 10% (or increases it) |
| 1 | Reduces time by less than about 50%, by augmenting or speeding up work |
| 2 | Reduces time by more than about 50%, but a human is needed in the loop throughout (legal, regulatory or quality-control reasons, or strong social norms) |
| 3 | Reduces time by more than about 75%, and a human is not needed in the loop day to day |

**MVO, Minimum Viable Output** (`prompts/mvo_prompt.md`): whether generative AI can independently produce an output that the task's intended recipient would accept.

| Score | Meaning |
|---|---|
| 0 | The task has no discrete, separable output (e.g. physical, relational or procedural), or AI cannot produce a usable version |
| 1 | AI can produce an output, but below the minimum quality the recipient would accept without substantial reworking |
| 2 | AI can produce an output at the lower end of acceptable quality: usable, but noticeably inferior to typical human output |
| 3 | AI can produce an output broadly comparable to typical human output, which the recipient would accept without significant reservations |

**Eloundou** (`prompts/eloundou_rubric_README.md`): the exposure rubric of Eloundou et al. (2023; 2024), "GPTs are GPTs", adapted to SOC 2020 tasks and the same 0–3 response format. It is included as a benchmark. The rubric text is not redistributed. The wording used is in Appendix A of the working paper. The categories, summarised:

| Score | Meaning |
|---|---|
| 0 | No exposure: direct LLM access cannot halve the time taken at equivalent quality |
| 1 | Direct exposure: an LLM alone (e.g. through a chat interface) can halve the time |
| 2 | Exposure through LLM-powered applications built on top of the model |
| 3 | Exposure given image capabilities (viewing, captioning and creating images) |

The Eloundou categories are closer to nominal than ordinal: 3 is not "more exposed" than 1 or 2, but exposed through a different capability. Means of Eloundou scores are reported for comparability with the other measures. Interpret them with care: the share of tasks exposed (`eloundou_share_exposed`) is the more meaningful summary.

## Rounds

| Round | Scored | Exposure and MVO panel | Eloundou model(s) |
|---|---|---|---|
| `v0` | 2 October 2025 (pilot; exposure only) | Gemini 2.5 Flash, DeepSeek V3.1 Terminus, GPT-5 mini (exposure only; MVO not scored) | Not scored |
| `v1` | February–March 2026 | Qwen 3.5 Flash, Gemini 3.1 Flash Lite, GPT-5.4, DeepSeek V3.2, Claude Haiku 4.5 | Gemini 3.1 Flash Lite |
| `v2` | 19–20 November 2026 (Eloundou: Gemini 20 November, other models 1 December) | Gemini 4 Carbon, DeepSeek V4 Pro, Claude Sonnet 5.5, GPT-6.1 Terra, Mistral Medium 3.5 | The same five models |

The exposure prompt and the task list were the same in all three rounds, and the MVO prompt was the same in v1 and v2. Round v0 was a pilot: three models, exposure only, no reasoning parameter sent. The summary files (`tasks_scores.csv`, `occupations_soc2020.csv`, `employment_regions_jun2026.csv`) are for round v2.

---

## `data/occupations_soc2020.csv`

One row per SOC 2020 group at each of the four levels: 9 Major, 26 Sub-Major, 104 Minor and 412 Unit groups (551 rows). Rows are in hierarchical order (1, 11, 111, 1111, 1112, …). Round v2.

| Column | Type | Description |
|---|---|---|
| `soc2020_code` | text | SOC 2020 code: 1 digit (Major), 2 (Sub-Major), 3 (Minor) or 4 (Unit) |
| `level` | text | `Major`, `Sub-Major`, `Minor` or `Unit` |
| `title` | text | SOC 2020 group title (ONS) |
| `n_subgroups` | integer | Number of groups one level below that are averaged to give this row (empty for Unit groups) |
| `n_tasks` | integer | Number of SOC 2020 tasks in the group |
| `exposure_mean` | number, 0–3 | Exposure score (see *Aggregation*) |
| `exposure_sd` | number | Standard deviation of the values averaged: task medians within a Unit group, or group means within a higher-level group |
| `exposure_model_sd` | number | Average disagreement between models: the task-level standard deviation across the five models, averaged in the same way as the score |
| `mvo_mean`, `mvo_sd`, `mvo_model_sd` | number | As above, for MVO |
| `eloundou_mean`, `eloundou_sd`, `eloundou_model_sd` | number | As above, for the Eloundou benchmark |
| `eloundou_share_exposed` | number, 0–1 | Share of tasks that a majority of models rate as exposed (Eloundou score 1–3; `eloundou_exposed` in `tasks_scores.csv`). For a Unit group, the share of its tasks; higher levels are unweighted means of the groups below, as for the scores. Because the Eloundou categories are not a ranking, this is the preferred Eloundou summary. |

**Aggregation.** For each task, the score on each dimension is the median of the five models' ratings. A Unit group's score is the mean of its tasks' medians. A Minor group's score is the unweighted mean of its Unit groups' scores, and so on up to Major groups. Groups are not weighted by employment or by number of tasks. Means and standard deviations are rounded to 2 decimal places at each level before the next level is calculated. To weight by employment, combine the Unit-group rows with `employment_regions_jun2026.csv`.

## `data/tasks_scores.csv`

One row per task (2,647 rows). Round v2.

| Column | Type | Description |
|---|---|---|
| `task_id` | text | Task identifier: the Unit group code and the task's position in the ONS list, e.g. `1111-T3` |
| `soc2020_unit` | text | SOC 2020 Unit group code (4 digits) |
| `unit_title` | text | SOC 2020 Unit group title |
| `task` | text | Task description (ONS SOC 2020 Volume 1) |
| `exposure_median` | number, 0–3 | Median of the models' exposure scores. Used for aggregation. |
| `exposure_mean` | number, 0–3 | Mean of the models' exposure scores (2 dp) |
| `exposure_sd` | number | Standard deviation across models (sample SD, 2 dp) |
| `exposure_n_models` | integer | Number of models with a valid score (5 for every v2 task) |
| `mvo_median`, `mvo_mean`, `mvo_sd`, `mvo_n_models` | | As above, for MVO |
| `eloundou_median`, `eloundou_mean`, `eloundou_sd`, `eloundou_n_models` | | As above, for the Eloundou benchmark |
| `eloundou_share_models_exposed` | number, 0–1 | Share of models rating the task as exposed (Eloundou score 1–3) |
| `eloundou_exposed` | 0 or 1 | 1 if a majority of models (at least 3 of 5) rate the task as exposed |
| `eloundou_mode` | integer, 0–3 | The category most models chose. Empty when two categories tie. |

## `data/ratings_raw_long.csv`

Every rating from every model in all three rounds: one row per task × round × dimension × model (76,763 rows: 2,647 tasks × 3 model–dimension pairs in v0, × 11 in v1 and × 15 in v2).

| Column | Type | Description |
|---|---|---|
| `task_id` | text | Task identifier (joins to `tasks_source.csv`) |
| `soc2020_unit` | text | SOC 2020 Unit group code |
| `round` | text | `v0`, `v1` or `v2` |
| `dimension` | text | `exposure`, `mvo` or `eloundou` |
| `model_id` | text | OpenRouter model ID (joins to `models.csv` with `round` and `dimension`) |
| `score` | integer, 0–3 | The model's score. Empty if the reply could not be parsed as a whole number from 0 to 3. |

Ten ratings are missing. Seven are in v1: six replies that could not be parsed, and one out-of-range score (Qwen 3.5 Flash, exposure, task 6240-T5, which returned 4). Three are in v0: replies that returned no score (one from Gemini 2.5 Flash, two from GPT-5 mini). v2 is complete.

## `data/justifications.jsonl`

The models' written answers, one JSON object per line, in the same order as `ratings_raw_long.csv`.

| Key | Description |
|---|---|
| `task_id`, `round`, `dimension`, `model_id` | As in `ratings_raw_long.csv` |
| `output` | MVO only: the model's statement of the task's primary output |
| `recipient` | MVO only: the model's statement of the output's intended recipient |
| `justification` | One-sentence justification for the score |

Read with, for example, `pandas.read_json("data/justifications.jsonl", lines=True)`.

## `data/models.csv`

One row per round × dimension × model (29 rows).

| Column | Description |
|---|---|
| `round`, `dimension`, `model_id` | As in `ratings_raw_long.csv` |
| `provider` | Model developer (the part of the OpenRouter ID before the slash) |
| `model_name` | The part of the OpenRouter ID after the slash |
| `scoring_dates` | Date or month range when the ratings were collected |
| `request_mode` | `real-time` (one API request per task) or `batch` (OpenRouter Batch API, same request bodies) |
| `reasoning_effort` | OpenRouter `reasoning.effort` parameter sent. `none` disables reasoning; `low` was used where a model does not accept `none` |
| `max_tokens` | Output token limit, if one was set |
| `temperature` | Not set, so the provider's default applied |
| `prompt_file` | The prompt template used |
| `notes` | Exceptions, e.g. requests resent after a batch failure |

All requests went through OpenRouter (https://openrouter.ai) as a single user message, with no system prompt.

## `data/tasks_source.csv`

The scoring input: the 2,647 tasks listed for the 412 Unit groups in ONS SOC 2020 Volume 1.

| Column | Description |
|---|---|
| `task_id` | Task identifier |
| `soc2020_unit`, `soc2020_minor`, `soc2020_sub_major`, `soc2020_major` | SOC 2020 codes at each level |
| `unit_title`, `minor_title`, `sub_major_title`, `major_title` | SOC 2020 titles at each level. `unit_title` fills `{job_title}` in the prompts. |
| `task` | Task description. Fills `{task}` in the prompts. |

## `data/employment_regions_jun2026.csv`

Employment by SOC 2020 group and UK region from the ONS Annual Population Survey (July 2025 – June 2026, all persons in employment), with the v2 scores attached. One row per group × region: 552 groups (all four levels plus the all-occupation total) × 12 regions. Built by `code/04_lfs_merge.py` from the Nomis download in `data/employment_source/`.

| Column | Description |
|---|---|
| `soc2020_code` | SOC 2020 code, or `Total` for all occupations |
| `level` | `Major`, `Sub-Major`, `Minor`, `Unit` or `All` |
| `title` | SOC 2020 group title |
| `region` | The nine English regions, Wales, Scotland and Northern Ireland |
| `employment` | Estimated number of people in employment. Empty where Nomis does not publish an estimate. |
| `ci95` | 95% confidence interval (±) |
| `nomis_flag` | Nomis reliability flags: `!` estimate and interval not available (sample size 0–2, or disclosive); `*` estimate and interval unreliable (sample size 3–9); `~` estimate is less than 500. Empty if none apply. |
| `exposure_mean`, `mvo_mean`, `eloundou_mean`, `eloundou_share_exposed` | The group's scores from `occupations_soc2020.csv` (empty for `Total`) |

Sums of Unit-group employment fall slightly short of the published totals because suppressed cells are empty.

## `data/validation/`

Written by `code/03_validation.py` from `ratings_raw_long.csv`, except `leave_one_out.csv` (see below).

- **`agreement_summary.csv`:** for each round and dimension rated by more than one model (v1 Eloundou had one model, so it is not included; v0 has exposure only):
  - Krippendorff's alpha, nominal (`alpha_nominal`), ordinal (`alpha_ordinal`) and interval (`alpha_interval`). Nominal is the appropriate one for Eloundou.
  - For Eloundou only, `alpha_exposed`: nominal alpha on whether each model rates the task as exposed (score 1–3) or not.
  - The mean across model pairs of Cohen's kappa, unweighted (`mean_kappa`) and quadratic-weighted (`mean_weighted_kappa`), and of the Spearman correlation (`mean_spearman`).
  - The share of tasks where all the round's models give the same score (`all_models_agree`).
  - The mean task-level standard deviation across models (`mean_task_sd`).
- **`agreement_pairwise.csv`:** for every pair of models in a round:
  - Cohen's kappa, unweighted (`kappa`) and quadratic-weighted (`weighted_kappa`), the Spearman correlation and the share of tasks with the same score (`exact_agreement`).
  - `n_tasks`: tasks both models scored.
- **`measure_correlations.csv`:** for each round that scored more than one measure (so not v0), Pearson and Spearman correlations between each pair of measures (exposure, MVO, Eloundou):
  - **At task level:** task medians.
  - **At Unit-group level:** the mean of those task scores.
- **`round_stability.csv`:** v1 against v2 for each dimension:
  - **At task level:** compares task medians. Adds the share of tasks with the same score (`exact_agreement`) and within one point (`within_one`).
  - **At Unit-group level:** compares the mean of task scores.
  - **At both levels:** Pearson and Spearman correlations, the mean in each round, and `mean_difference` (v2 − v1).
  - **`eloundou_gemini`:** v1 Eloundou was scored by one model (Gemini 3.1 Flash Lite). This row compares it with v2's Gemini model alone, for a like-for-like comparison.
- **`leave_one_out.csv`:** sensitivity of the v2 Unit-group scores to the make-up of the panel. Computed from the v2 rows of `ratings_raw_long.csv` in the authors' analysis code (it is not written by `code/03_validation.py`). It reproduces Table 4 of the working paper. One row per round × variant × dimension (exposure and MVO):
  - `round`: `v2`.
  - `variant`: the full panel (task median), the mean of the five models instead of the median, or the median without one model (named by its OpenRouter ID).
  - `spearman`: Spearman correlation of the variant's Unit-group scores with the full panel's.
  - `uk_weighted`: the UK mean of the variant's Unit-group scores, weighted by employment.

## `data/v1_march2026/`

The files released with the working paper in March 2026, unchanged. Their column layout differs from the v2 files:

- **`SOC2020_occupation_{exposure,mvo,eloundou}_scores.csv`:** `soc_code`, `mean`, `stdev`, `description`, `group` (level) and `group_count` (tasks for Unit groups; subgroups otherwise). Same aggregation as above.
- **`SOC2020_tasks_scored_{exposure,mvo}_tidied.csv`:**
  - The ONS SOC 2020 structure, including header rows for Major, Sub-Major and Minor groups.
  - One `Output_`, `Recipient_`, `Score_` and `Justification_` column per model, then `Score_Mean`, `Score_StdDev` and `Score_Median`.
  - In the exposure file the `Output_` and `Recipient_` columns are empty.
- **`SOC2020_tasks_scored_eloundou.csv`:** the same layout for the single Eloundou model, without summary columns.
- **`lfs_sept_2025_with_scores.csv`:** employment by SOC 2020 group and region (APS, October 2024 – September 2025) with the v1 `ai_exposure_score` and `mvo_score`.

The v1 rows of `ratings_raw_long.csv` and `justifications.jsonl` contain the same ratings in the v2 layout.
