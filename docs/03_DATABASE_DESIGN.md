# Database Design (initial logical schema)

These candidate records describe the target domain. Check [project state](PROJECT_STATE.md)
for implemented persistence and the scope of any approved migration work.

## Implemented through revision 0005

[CareerGoal](../backend/app/models/goal.py) uses the single local workspace.
`trajectory.career_goals` stores a UUID, title, free-text target role, weekly
hours, target date, optional description, status and creation/update timestamps.
The partial unique index reserves one slot across active and paused rows.
Closed records are retained. A deletion archives the goal and sets `deleted_at`
in one transaction. Only rows without a deletion timestamp are visible.
See [goal behavior](../README.md#career-goals).

The [catalog](../backend/app/models/catalog.py) uses stable text IDs and unique
names for `career_roles` and `skills`. Each `role_skill_requirements` row has
a composite role and skill primary key, foreign keys, a required flag and
checked importance and proficiency values. The skill index supports reverse
lookups. Goals retain their free-text name alongside an optional indexed
`target_role_id` foreign key. There is no automatic text matching.

The [seed migration](../backend/alembic/versions/0004_role_catalog.py) owns
these versioned examples. Public catalog routes only read them. Keep later job
evidence and learner assessments separate from these suggestions.

[SkillReport](../backend/app/models/profile.py) records each change in
`trajectory.skill_reports`. The composite primary key indexes
`(skill_id, source, version)`. A foreign key references `skills.id`, so one
rating follows the learner across roles. Version starts at one. Source is
restricted to `self_report`. Future evidence sources can have independent
revision streams and provenance without changing existing self-reports.

The nullable level accepts integers 1–5. No row means never reported. A null
revision records a reset. Both read as unknown with no current evidence.
The first and latest revision timestamps supply profile creation and update
times. A skill row lock serializes writes and the service checks the expected
version inside the transaction. Provisioning denies runtime updates and
deletes on the history table. [Comparisons](../README.md#personal-skill-profile)
are calculated on read and never stored as evidence.

## Proposed identity and goal extensions
- users(id, created_at, display_name, timezone)
- user_preferences(user_id, available_hours_per_week, preferred_languages, learning_preferences)
- career_goals(id, user_id, target_comp_min, target_comp_max, currency, location, target_date, experience_band, status)

## Market intelligence
- companies(id, canonical_name, website)
- job_postings(id, company_id, title, location, experience_text, description_raw, source_url, collected_at, posting_date, status)
- compensation_evidence(id, job_posting_id, amount_min, amount_max, currency, compensation_type, source_url, observed_at, confidence)
- Extend career roles with evidence from postings using job_role_mappings.
- job_role_mappings(job_posting_id, role_id, confidence)
- job_skill_mentions(id, job_posting_id, skill_id, mention_type, evidence_text, extraction_version)

## Skills and resources
- Extend catalog skills with aliases and dependencies.
- skill_aliases(id, skill_id, alias)
- skill_dependencies(skill_id, prerequisite_skill_id, dependency_type, confidence, source)
- Link posting evidence to role requirements with source and collection time.
- resources(id, title, resource_type, source_name, source_url, author, published_at, collected_at, metadata_json, quality_status)
- resource_skills(resource_id, skill_id, relevance, rationale)
- resource_embeddings(resource_id, embedding) -- pgvector, dimension fixed by selected embedding model

## User capability and planning
- user_skill_estimates(id, user_id, skill_id, estimated_level, evidence_type, confidence, assessed_at)
- roadmaps(id, user_id, career_goal_id, version, status, rationale, created_at)
- roadmap_tasks(id, roadmap_id, skill_id, title, description, scheduled_start, scheduled_end, status, estimated_minutes)
- learning_sessions(id, user_id, roadmap_task_id, started_at, ended_at, outcome, notes)

## Assessment and interviews
- assessments(id, title, assessment_type, blueprint_version, duration_seconds, created_at)
- assessment_questions(id, assessment_id, skill_id, question_type, difficulty, prompt, rubric_json, version)
- assessment_attempts(id, user_id, assessment_id, started_at, submitted_at, conditions_json, score_json)
- submissions(id, attempt_id, question_id, response_json, elapsed_seconds, hints_used, grade_json)
- interview_sessions(id, user_id, interview_type, role_id, started_at, ended_at, status)
- interview_turns(id, session_id, sequence, speaker, content, created_at)
- interview_evaluations(id, session_id, rubric_version, scores_json, evidence_json, created_at)
- mistakes(id, user_id, skill_id, source_type, source_id, category, evidence, created_at)

## Design rules
- Preserve history; estimates are append-only or versioned.
- Store source provenance and collection timestamps for external claims.
- Use foreign keys and uniqueness constraints where appropriate.
- Add indexes after query patterns are known.
- Do not store raw secrets or unnecessary sensitive personal data.
- The exact SQL schema will be finalized during implementation with explicit migration files.
