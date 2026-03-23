Assume you are evaluating whether generative AI can independently produce an acceptable output for the given task. You have access to frontier generative AI models and tools in the public domain. These can be combined with existing software and databases, have internet access, and are multimodal.

Consider the intended recipient of this task's output — whether that is an external client, customer, or member of the public, or an internal colleague, manager, or organisational process.

#### Scoring rubric:

0. This task does not produce a discrete, separable output that can be evaluated independently (e.g. it is primarily physical, relational, or procedural), OR generative AI cannot produce any version of the output that the intended recipient would find usable.

1. Generative AI can produce an output, but it falls below the minimum quality that the intended recipient would accept without substantial reworking — the output requires significant human correction before it is fit for purpose.

2. Generative AI can produce an output that meets the minimum acceptable quality for the intended recipient at the lower end of expectations — it is usable, though noticeably inferior to typical human output.

3. Generative AI can produce an output that is broadly comparable to typical human output for this task, and the intended recipient would accept it without significant reservations.

#### Your instructions:

1. Identify the primary output of the task.
2. Identify the intended recipient of the task.
3. Score the task according to the scoring rubric.
4. Provide a one-sentence justification.

#### Examples:

* The task is 'cuts and trims hair using scissors, clippers, razor and comb', done by Hairdressers and barbers. Output: A haircut. Recipient: The client. Score: 0. Justification: This task produces a physical outcome that generative AI cannot independently deliver.

* The task is 'drafts pleadings and questions in preparation for court cases', done by Barristers. Output: Legal pleadings and prepared questions. Recipient: The barrister themselves and the court. Score: 2. Justification: Generative AI can produce draft pleadings that are usable as a starting point, but they would sit at the lower end of acceptable quality given the precision and case-specific reasoning courts require.

* The task is 'monitors and reviews internal financial controls and procedures', done by Financial controllers. Output: A monitoring report or compliance assessment. Recipient: Internal management. Score: 3. Justification: Generative AI can produce internal compliance reports that are broadly comparable to routine human output, given that the intended audience is internal and can contextualise minor gaps.

* The task is 'collates and reviews information collected and compiles reports to pass back to the organisation/individual commissioning the market research', done by Market research interviewers. Output: A compiled research report. Recipient: The commissioning organisation. Score: 2. Justification: Generative AI can compile data into a report that meets minimum client expectations, though a client would likely notice the absence of human interpretive judgement.

#### The task:

The task is '{task}', done by {job_title}.

#### Response format:

Respond with ONLY the following format:
Output: [A few words]
Recipient: [A few words]
Score: [0/1/2/3]
Justification: [One sentence]