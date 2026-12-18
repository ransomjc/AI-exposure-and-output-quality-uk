# Changelog

## 2.1.0 (December 2026)

Adds the pilot scoring round (v0) and a panel-sensitivity table. Existing scores are unchanged.

- `data/ratings_raw_long.csv` and `data/justifications.jsonl`: 7,941 exposure ratings and justifications from the October 2025 pilot (round `v0`). Three models (Gemini 2.5 Flash, DeepSeek V3.1 Terminus, GPT-5 mini) scored all 2,647 tasks on 2 October 2025 with the same exposure prompt and task list as v1 and v2. No reasoning parameter was sent. MVO and Eloundou et al. were not scored in this round. Three ratings returned no score and are stored as missing.
- `data/models.csv`: three rows for round v0.
- `data/validation/leave_one_out.csv` (new): v2 Unit-group scores recomputed with each model left out in turn, and with the mean instead of the median. It gives the Spearman correlation with the full panel and the UK employment-weighted mean (Table 4 of the working paper).
- `data/validation/agreement_summary.csv` and `agreement_pairwise.csv`: rows added for v0 exposure; the v1 and v2 rows are unchanged.
- `code/03_validation.py`: skips rounds that scored only one measure when correlating measures, so that it runs with v0 in the ratings file.
- `code/requirements.txt`: adds `scipy`, which pandas needs for the Spearman correlations in `03_validation.py` (missing from 2.0.0).

## 2.0.0 (December 2026)

Second scoring round (v2) and restructured for deposit on Zenodo.

**New scores**
- All 2,647 tasks rescored for exposure and MVO by a new panel of five models (Gemini 4 Carbon, DeepSeek V4 Pro, Claude Sonnet 5.5, GPT-6.1 Terra, Mistral Medium 3.5), 19 November 2026. Prompts unchanged from v1.
- Eloundou benchmark rescored by the same five-model panel (Gemini 4 Carbon on 20 November 2026, the other four on 1 December 2026). v1 used one model. New task-level columns give the share of models rating each task exposed, a majority flag and the modal category.
- v2 exposure scores are lower than v1 (mean task median 1.05 against 1.29). MVO is close to v1 (0.96 against 1.00). Rankings are stable: Unit-group correlations with v1 are 0.94 (exposure) and 0.95 (MVO). See `data/validation/round_stability.csv`.

**New files**
- `data/ratings_raw_long.csv` and `data/justifications.jsonl`: every model's rating and written answer, for both rounds.
- `data/models.csv`: model IDs and request settings for each round.
- `data/tasks_source.csv`: the SOC 2020 task text and codes that were scored.
- `data/occupations_soc2020.csv` and `data/tasks_scores.csv`: exposure, MVO and Eloundou in one table at each level, with the spread across models.
- `data/employment_regions_jun2026.csv`: Nomis APS employment by occupation and UK region (July 2025 to June 2026), with scores attached.
- `data/validation/`: inter-model agreement, correlations between the three measures, and v1 to v2 stability.
- `eloundou_share_exposed` in `occupations_soc2020.csv`: the share of tasks that a majority of models rate exposed (any Eloundou category), which is a better summary of a categorical scale than the mean.
- `code/`, `codebook/data_dictionary.md`, `CITATION.cff`, licences.

**Changes**
- The v1 files are kept unchanged in `data/v1_march2026/`.
- In the long-format ratings, one out-of-range v1 rating (Qwen, exposure, task 6240-T5, score 4) is stored as missing (the March tables included it). Recomputing v1 from the raw ratings therefore differs from the March tables for SOC 6240 and its parent groups (by at most 0.08), and by 0.01 for SOC 821 (rounding).
- Removed files outside the scope of this dataset (company case study, city readiness, high-exposure summaries).
- The Eloundou benchmark prompt, adapted from Eloundou et al., is not redistributed. See `prompts/eloundou_rubric_README.md` for the sources, the changes made and the wording (Appendix A of the working paper).

## 1.0.0 (March 2026)

First release, accompanying the working paper *A Framework for Assessing AI Exposure and Output Quality Across UK Occupations and Regions* (March 2026, doi:10.2139/ssrn.6460768). Exposure and MVO scored by five models (Qwen 3.5 Flash, Gemini 3.1 Flash Lite, GPT-5.4, DeepSeek V3.2, Claude Haiku 4.5) in February and March 2026; Eloundou benchmark by Gemini 3.1 Flash Lite. Files are in `data/v1_march2026/`.
