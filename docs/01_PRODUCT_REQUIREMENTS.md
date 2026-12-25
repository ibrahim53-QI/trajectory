# Product Requirements Document

## 1. Product summary
Trajectory is a local-first personal career intelligence and development platform. A user states a career objective and receives an evidence-backed view of relevant roles, companies, compensation evidence, skill requirements, a personalized development plan, learning resources, assessments, mock interviews, and progress analysis.

## 2. Problem
Independent learners face fragmented information, noisy resources, unclear role requirements, weak planning, and poor feedback on actual competence. Course completion and activity tracking do not establish job readiness.

## 3. Product thesis
A persistent model of a person's career goal, skills, learning evidence, assessment outcomes, and target-role requirements can connect otherwise disconnected learning and interview tools into a useful development feedback loop.

## 4. Initial user
A self-directed learner preparing for early-career software engineering or AI engineering roles in India. Initial deployment is single-user and local. Multi-user support is a later product decision.

## 5. Core journey
1. Enter compensation target, location, experience band, timeline, interests, and available hours.
2. Explore relevant role families and actual job postings.
3. Inspect normalized skill requirements and hiring-process evidence.
4. Complete a baseline skills assessment.
5. See gaps between demonstrated capability and target requirements.
6. Discover resources with transparent ranking reasons and source provenance.
7. Generate and approve a feasible roadmap.
8. Execute daily tasks and record evidence.
9. Complete timed tests, coding assessments, and mock interviews.
10. Review mistakes and weekly/monthly/quarterly progress.
11. Adapt the plan based on evidence.

## 6. Functional requirements

### FR-01 Career objective
Capture target compensation range, geography, experience level, target date, preferred role families, and available study hours. Compensation is a search filter, not a promise.

### FR-02 Career market intelligence
Collect permitted public job-posting data and user-provided postings. Preserve original text, source URL, collection time, location, experience requirements, role title, and extraction confidence.

### FR-03 Role and company exploration
Show role families, companies, job-posting evidence, required/preferred skills, responsibilities, experience bands, and hiring-process information where supported.

### FR-04 Compensation evidence
Separate disclosed salary, third-party reported salary, user-provided offer evidence, and estimates. Show source, date, compensation type, and confidence. Never invent undisclosed salary values.

### FR-05 Skill intelligence
Maintain normalized skills, aliases, categories, prerequisite relationships, role-skill mappings, and evidence supporting each mapping.

### FR-06 Baseline assessment
Estimate proficiency using assessments and evidence. A self-reported level must be distinguished from demonstrated proficiency.

### FR-07 Resource discovery
Discover and catalog videos, courses, books, documentation, repositories, and papers. Store metadata, source, freshness, skill mapping, and ranking rationale.

### FR-08 Roadmap generation
Generate a schedule that respects prerequisites, available time, deadlines, priorities, and user constraints. User approves material changes.

### FR-09 Execution tracking
Track tasks, sessions, duration, completion, notes, and evidence. Preserve history.

### FR-10 Assessments
Support quizzes, timed tests, coding exercises, and cumulative assessments. Store question versions, attempts, time, hints, submissions, and results.

### FR-11 Mock interviews
Support text-first DSA, CS fundamentals, system design, project defense, and behavioral interviews. Store transcript, rubric, follow-ups, and evidence-backed feedback.

### FR-12 Mistake intelligence
Classify knowledge gaps, conceptual misunderstandings, application failures, logic errors, implementation errors, time-management issues, communication issues, and careless mistakes.

### FR-13 Progress analytics
Provide weekly, monthly, and quarterly views. Compare performance only when assessment difficulty and conditions are sufficiently comparable; disclose limitations.

### FR-14 Adaptive planning
Recommend interventions based on assessment evidence, retention, execution, and role priorities. Explain why the plan changed.

## 7. Non-functional requirements
- Local-first: core app and inference can run without paid APIs.
- Reliability: database is source of truth; model unavailability must not destroy core tracking or assessment functionality.
- Performance: fast navigation, lazy-loaded 3D, graceful fallback without WebGL, reduced-motion support.
- Security: validate inputs, protect secrets, isolate code execution, treat retrieved content as untrusted.
- Observability: record workflow outcomes, latency, errors, model/provider metadata, and evaluation results without leaking sensitive content.
- Maintainability: modular monolith, typed interfaces, migrations, tests, architecture decision records.
- Data integrity: preserve source provenance and historical records.

## 8. Explicit non-goals for V1
- Guaranteed salary or job-placement prediction.
- Automatic job applications or sending messages on the user's behalf.
- Multi-tenant SaaS and public accounts.
- Voice interviews.
- Fully autonomous multi-agent collaboration.
- Fine-tuning a foundation model.
- Kubernetes or microservices.

## 9. Success criteria for the personal experiment
- User can trace career recommendations to real sources.
- Roadmap fits declared time and prerequisite constraints.
- Weekly assessment results identify actionable weaknesses.
- Interview feedback is rubric-based and reviewable.
- Historical capability evidence is preserved.
- The user can demonstrate sustained use and report measured outcomes without attributing causality beyond the evidence.
