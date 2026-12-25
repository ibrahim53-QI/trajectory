# Evaluation Strategy

## Product evaluation
- Career extraction: precision/recall on manually labeled job descriptions.
- Skill normalization: alias mapping accuracy and false-merge rate.
- Resource retrieval: precision@k, recall@k, and human relevance judgments.
- Roadmaps: constraint violations, prerequisite violations, workload feasibility, and user acceptance.
- Assessments: answer-key correctness, test-case coverage, and difficulty consistency.
- Interview feedback: rubric agreement with human reviewers, evidence support, and repeatability.
- Progress: compare only assessments with sufficiently comparable blueprint, difficulty, and conditions.

## Operational evaluation
Record request latency, model latency, tool latency, errors, retries, memory use, and model/provider versions.

## Regression corpus
Every meaningful extraction, planning, retrieval, or grading failure should become a reproducible test case. Keep golden examples and version prompts/rubrics.

## Initial benchmark set
Start with small manually reviewed fixtures: job descriptions, resource records, skill aliases, roadmap scenarios, assessment answers, and interview transcripts. Expand based on real failures.

## Claims
Do not claim job-readiness prediction or causal career improvement without appropriate evidence. Report uncertainty and sample limitations.
