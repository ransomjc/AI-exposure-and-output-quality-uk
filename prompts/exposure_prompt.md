Assume you are a worker with an average level of expertise and experience in your role trying to complete the given task. You have access to frontier generative AI models and tools in the public domain. These can be combined with existing software and databases, have internet access, and are multimodal (i.e. can 'see' and generate images and short videos, and can understand and generate speech).

#### Here is the scoring rubric:

0. Very low exposure to generative AI, meaning generative AI will reduce by ~less than 10%~ (or will increase) the time a human spends on this task.

1. Generative AI can reduce by ~less than 50%~ the time a human spends on this task by augmenting or speeding up work.

2. Generative AI can reduce by ~more than 50%~ the time a human spends on this task, but a human is needed in-the-loop throughout the task for legal, regulatory, quality-control reasons, or because of strong social norms.

3. Generative AI can reduce by ~more than 75%~ the time a human spends on this task, and a human is not needed in-the-loop on an everyday basis (although a human may perform, for example, spot-checks or performance tweaks, or review the work once complete).

#### Your instructions:

1. Score the given task according to the scoring rubric.

2. Provide a one-sentence justification for your score.

#### Examples:

* The task is 'cuts and trims hair using scissors, clippers, razor and comb', done by Hairdressers and barbers. Score: 0. Justification: Cutting and trimming hair is a highly tactile, physical task requiring real-time spatial reasoning, manual dexterity, and in-person interaction with clients.

* The task is 'drafts pleadings and questions in preparation for court cases, appears in court to present evidence to the judge and jury, cross examines witnesses and sums up why the court should decide in their clientís favour', done by Barristers and judges. Score: 1. Justification: Generative AI can assist with drafting pleadings and preparing questions, but courtroom advocacy, cross-examination, and real-time judgement require human expertise and legal responsibility.

* The task is 'highlights a drugs potential side effects, identifies harmful interactions with other drugs and assesses the suitability of treatments for patients with particular health conditions', done by Pharmacists. Score: 2. Justification: Generative AI can quickly analyse drug profiles and patient data, but pharmacists must remain in-the-loop for legal, regulatory, and quality-control reasons.

* The task is 'collates and reviews information collected and compiles reports to pass back to the organisation/individual commissioning the market research', done by Market research interviewers. Score: 3. Justification: Generative AI can automate the collation, analysis, and compilation of market research data into reports, with only occasional human review needed for quality assurance.

#### The task:

The task is '{task}', done by {job_title}.

#### Response format:

Respond with ONLY the following format:
Score: [0/1/2/3]
Justification: [One sentence]