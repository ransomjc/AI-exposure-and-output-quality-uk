# Eloundou benchmark rubric

The Eloundou benchmark scores (`dimension = eloundou` in `data/ratings_raw_long.csv`) were produced with a prompt adapted from the exposure rubric of Eloundou et al. The rubric text is not reproduced in this repository (which has a CC BY 4.0 license).

## Sources

- Eloundou, T., Manning, S., Mishkin, P. and Rock, D. (2023). *GPTs are GPTs: An early look at the labor market impact potential of large language models*. arXiv:2303.10130. https://arxiv.org/abs/2303.10130
- Eloundou, T., Manning, S., Mishkin, P. and Rock, D. (2024). GPTs are GPTs: Labor market impact potential of LLMs. *Science*, 384(6702), 1306–1308. https://doi.org/10.1126/science.adj0998

## Adapted wording

The prompt as used, word for word, is given in Appendix A of the working paper:

Ransom, J. and Whittle, R. *A Framework for Assessing AI Exposure and Output Quality Across UK Occupations and Regions*. SSRN. https://dx.doi.org/10.2139/ssrn.6460768

## How it differs from the original

- **Occupation and task:** the original uses O\*NET occupations and tasks. Here they are replaced with SOC 2020 descriptions: the unit group title (`unit_title`) and the task statement (`task`) from `data/tasks_source.csv`.
- **Scale:** the categories E0–E3 are scored as 0–3. 0 = no exposure, 1 = direct exposure to the LLM, 2 = exposure through LLM-powered applications, 3 = exposure given image capabilities.
- **Response format:** the model is asked to reply with a score and a one-sentence justification, in the same format as the exposure and MVO prompts (see `prompts/exposure_prompt.md`).

The prompt was sent in the same way as the other two: as a single user message with no system prompt, through OpenRouter, using the models and settings listed in `data/models.csv`.

## Re-running the benchmark

`code/01_score_tasks.py --dimension eloundou` reads the prompt from `prompts/eloundou_prompt.md`, which is not included in the repository and can be created by copying the wording from Appendix A of the working paper.