import { useEffect, useState } from "react";
import { historyFor, levels, type Level, type ProfileSkill, type Revision, type useProfile } from "@/lib/profile";
import "./skill-profile.css";

type State = ReturnType<typeof useProfile>;
const steps = [1, 2, 3, 4, 5] as const;

function label(level: Level | null) {
  return level === null ? "Unknown" : `${level} · ${levels[level]}`;
}

function History({ id }: { id: string }) {
  const [rows, setRows] = useState<Revision[]>();
  const [error, setError] = useState("");
  useEffect(() => {
    let live = true;
    historyFor(id).then((data) => {
      if (!Array.isArray(data)) throw new Error("Invalid history response.");
      if (live) setRows(data);
    }).catch((err) => { if (live) setError(err.message); });
    return () => { live = false; };
  }, [id]);
  if (error) return <p role="alert">{error} Reopen history to retry.</p>;
  if (!rows) return <p role="status">Loading history…</p>;
  if (!rows.length) return <p>No reports yet.</p>;
  return <ol className="report-history">{rows.map((row) =>
    <li key={row.version}>
      <strong>{label(row.level)}</strong>
      <span>{row.level === null ? "Self-report cleared" : "Self-reported"}</span>
      <time dateTime={row.recorded_at}>{new Date(row.recorded_at).toLocaleString()}</time>
    </li>)}</ol>;
}

function Rating({ item, state }: { item: ProfileSkill; state: State }) {
  const { skill, current_level: current, comparison } = item;
  const [draft, setDraft] = useState(current);
  const [error, setError] = useState("");
  const [expanded, setExpanded] = useState(false);
  const target = comparison?.required_level;
  const saving = state.saving === skill.id;

  async function save() {
    setError("");
    try {
      await state.save(item, draft);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save this level.");
    }
  }

  return <article className="rating" aria-label={skill.name}>
    <div className="rating-main">
      <div>
        <span className="eyebrow">{skill.category}{comparison && (comparison.is_required ? " · Required" : " · Optional")}</span>
        <h3>{skill.name}</h3>
        <p>{item.evidence_source === "self_report" ? "Self-reported" : "No current report"} · {label(current)}</p>
        <button className="profile-link" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>
          {expanded ? "Hide history" : "View history"}
        </button>
      </div>
      <div className="comparison">
        {comparison && <>
          <strong data-priority={comparison.priority}>
            {comparison.priority === "unassessed" ? "Unassessed"
              : comparison.priority === "met" ? "At or above target"
              : comparison.priority === "optional" ? "Optional gap" : `${comparison.priority} priority`}
          </strong>
          <p>Target {label(comparison.required_level)}{comparison.gap !== null && ` · Gap ${comparison.gap}`}</p>
        </>}
        <div className="level-track" aria-hidden="true">{steps.map((step) =>
          <i key={step} data-filled={current !== null && step <= current} data-target={step === target} />)}
        </div>
        <p>{comparison?.reason ?? "No target for this skill."}</p>
      </div>
      <div className="report-editor">
        <label>Self-reported level
          <select aria-label={`Self-reported level for ${skill.name}`} value={draft ?? ""}
            disabled={!!state.saving} onChange={(event) => {
              setDraft(event.target.value ? Number(event.target.value) as Level : null);
              setError("");
            }}>
            <option value="">Unknown</option>
            {steps.map((step) => <option key={step} value={step}>{label(step)}</option>)}
          </select>
        </label>
        <button className="primary-button" onClick={save} disabled={!!state.saving || draft === current}>
          {saving ? "Saving level…" : draft === null && current !== null ? "Clear level" : "Save level"}
        </button>
      </div>
    </div>
    {error && <p role="alert">{error} <button className="profile-link" onClick={state.reload}>Reload profile</button></p>}
    {expanded && <History id={skill.id} />}
  </article>;
}

export default function SkillProfile({ state }: { state: State }) {
  const { profile, saving, error, notice } = state;
  const [all, setAll] = useState(false);
  const role = profile?.target_role;
  const targetSkills = profile?.skills.filter((row) => row.comparison) ?? [];
  const rows = role && !all ? targetSkills : profile?.skills;
  const high = targetSkills.filter((row) => row.comparison?.priority === "high");
  const unknown = targetSkills.filter((row) => row.comparison?.priority === "unassessed");

  return <section id="skills" aria-labelledby="profile-heading">
    <div className="section-heading"><div>
      <div className="eyebrow">04 / PERSONAL SKILLS</div>
      <h2 id="profile-heading">Skill profile</h2>
    </div></div>
    {error ? <p role="alert">{error} <button className="profile-link" onClick={state.reload}>Retry profile</button></p>
      : !profile ? <p role="status">Loading skill profile…</p>
      : <>
        <div className="profile-intro">
          {role ? <>
            <h3>Gap analysis · {role.name}</h3>
            <p>{high.length} high priority · {unknown.length} unassessed · {targetSkills.length} role skills</p>
            <div className="skill-filters">
              <button aria-pressed={!all} disabled={!!saving} onClick={() => setAll(false)}>Target skills</button>
              <button aria-pressed={all} disabled={!!saving} onClick={() => setAll(true)}>All skills</button>
            </div>
          </> : <p><a className="profile-link" href="#roles">Link a role to your goal</a> to see gaps. You can rate any skill now.</p>}
          <p>Choose 1 (Beginner) through 5 (Expert), or Unknown. Self-reports are unverified. Clearing a level keeps its history.</p>
          <p>Filled bars show your saved level. The outline marks the example target. Gap = target − self-report. A negative gap means your rating is above target.</p>
          {role && <p>Required gaps take the role’s importance. Optional gaps stay separate. Unknown levels have no numerical gap.</p>}
        </div>
        <p role="status" className="profile-notice">{notice}</p>
        {!rows?.length ? <p>No skills available in this view.</p> :
          rows.map((item) => <Rating key={`${item.skill.id}-${item.version}`} item={item} state={state} />)}
      </>}
  </section>;
}
