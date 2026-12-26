"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { ArrowUpRight, CalendarDays, Clock3, Target, X } from "lucide-react";
import type { Role } from "@/lib/catalog";
import { createGoal, deleteGoal, listGoals, updateGoal, type Goal, type GoalFields, type GoalStatus } from "@/lib/goals";
import "./goal-card.css";

function tomorrow() {
  const date = new Date();
  date.setDate(date.getDate() + 1);
  return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-");
}

function message(error: unknown) {
  return error instanceof Error ? error.message : "Something went wrong. Try again.";
}

function GoalEditor({ goal, selected, close, saved }: {
  goal: Goal | null;
  selected: Role | null;
  close: () => void;
  saved: (goal: Goal) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState<GoalStatus>(goal?.status ?? "active");
  const linked = selected ?? (goal?.target_role_id ? { id: goal.target_role_id, name: goal.target_role } : null);
  const [roleName, setRoleName] = useState(linked?.name ?? goal?.target_role ?? "");
  const closing = status === "completed" || status === "archived";

  useEffect(() => {
    const element = dialog.current!;
    element.showModal();
    return () => element.close();
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving) return;
    const data = new FormData(event.currentTarget);
    const fields: GoalFields = {
      title: String(data.get("title")).trim(),
      target_role: roleName.trim(),
      target_role_id: linked && roleName.trim() === linked.name ? linked.id : null,
      weekly_hours: Number(data.get("weekly_hours")),
      target_date: String(data.get("target_date")),
      description: String(data.get("description")).trim() || null,
    };
    if (!fields.title || !fields.target_role) {
      setError("Enter a goal title and a target role.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      if (goal) {
        const changes = Object.fromEntries(
          Object.entries({ ...fields, status }).filter(([key, value]) => goal[key as keyof Goal] !== value)
        );
        if (Object.keys(changes).length === 0) {
          close();
          return;
        }
        saved(await updateGoal(goal.id, changes));
      } else {
        saved(await createGoal(fields));
      }
    } catch (err) {
      setError(message(err));
      setSaving(false);
    }
  }

  return <dialog ref={dialog} className="goal-dialog" aria-labelledby="editor-title"
    onCancel={(event) => { event.preventDefault(); if (!saving) close(); }}>
    <form onSubmit={submit} aria-busy={saving}>
      <div className="card-topline"><span>02 / DESTINATION</span>
        <button type="button" className="icon-button" aria-label="Close" disabled={saving} onClick={close}><X size={16} /></button>
      </div>
      <h2 id="editor-title">{goal ? "Edit career goal" : "Set your career goal"}</h2>
      <fieldset disabled={saving}>
        <label>Goal title<input name="title" required maxLength={120} defaultValue={goal?.title} placeholder="Build a backend portfolio" /></label>
        <label>Target role<input name="target_role" required maxLength={100} value={roleName} onChange={(event) => setRoleName(event.target.value)} placeholder="Backend engineer" /></label>
        {linked && <p className="goal-copy">{roleName.trim() === linked.name
          ? "Linked to the selected role when saved."
          : "A custom title will disconnect this goal from the role catalog."}</p>}
        <div className="goal-pair">
          <label>Hours per week<input name="weekly_hours" type="number" min="0.5" max="168" step="0.5" required defaultValue={goal?.weekly_hours} placeholder="8" /></label>
          <label>Target date<input name="target_date" type="date" required min={goal && goal.target_date < tomorrow() ? undefined : tomorrow()} defaultValue={goal?.target_date} /></label>
        </div>
        <label>Description (optional)<textarea name="description" rows={3} maxLength={2000}
          defaultValue={goal?.description ?? ""} placeholder="What will you be able to do?" /></label>
        {goal && <label>Status<select name="status" value={status} onChange={(event) => setStatus(event.target.value as GoalStatus)}>
          <option value="active">Active</option>
          <option value="paused">Paused</option>
          {goal.status === "active" && <option value="completed">Completed</option>}
          <option value="archived">Archived</option>
        </select></label>}
      </fieldset>
      {closing && <p className="goal-note">This closes the goal permanently. Its details will be read-only.</p>}
      {error && <p role="alert" className="goal-error">{error}</p>}
      <div className="goal-actions">
        <button type="button" disabled={saving} onClick={close}>Cancel</button>
        <button className="primary-button" type="submit" disabled={saving}>
          {saving ? "Saving…" : closing ? (status === "completed" ? "Complete goal" : "Archive goal") : goal ? "Save changes" : "Save goal"}
        </button>
      </div>
    </form>
  </dialog>;
}

function GoalSummary({ goal }: { goal: Goal }) {
  return <div className="goal-summary">
    <h2>{goal.title}</h2>
    <p>{goal.target_role}</p>
    <div><Clock3 size={15} /> {goal.weekly_hours} hours / week</div>
    <div><CalendarDays size={15} /> Target <time dateTime={goal.target_date}>{new Date(goal.target_date + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })}</time></div>
    {goal.description && <p className="goal-description">{goal.description}</p>}
  </div>;
}

export function useGoals() {
  const [goals, setGoals] = useState<Goal[]>([]);
  const goal = goals[0] ?? null;
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [editor, setEditor] = useState<{ selected: Role | null } | null>(null);
  const [attempt, setAttempt] = useState(0);
  const open = goal?.status === "active" || goal?.status === "paused";

  useEffect(() => {
    let live = true;
    listGoals().then((result) => { if (live) setGoals(result); })
      .catch((err) => { if (live) setError(message(err)); })
      .finally(() => { if (live) setLoading(false); });
    return () => { live = false; };
  }, [attempt]);

  function edit(selected: Role | null = null) {
    setNotice("");
    setDeleteError("");
    setEditor({ selected });
  }

  function saved(result: Goal) {
    setGoals((items) => [result, ...items.filter(({ id }) => id !== result.id)]);
    setNotice(open ? "Changes saved." : "Career goal saved.");
    setEditor(null);
  }

  async function remove(item: Goal) {
    if (deleting || !window.confirm(`Delete “${item.title}” from your goals and history? You cannot undo this in the app.`)) return;
    setDeleting(true);
    setNotice("");
    setDeleteError("");
    try {
      await deleteGoal(item.id);
      setGoals((items) => items.filter(({ id }) => id !== item.id));
      setNotice("Goal deleted.");
    } catch (err) {
      setDeleteError(message(err));
    } finally {
      setDeleting(false);
    }
  }

  function retry() {
    setLoading(true);
    setError("");
    setAttempt(attempt + 1);
  }

  return { goals, goal, open, loading, error, retry, editor, edit, saved, close: () => setEditor(null),
    deleting, deleteError, remove, notice };
}

export default function GoalCard({ state }: { state: ReturnType<typeof useGoals> }) {
  const { goals, goal, open, loading, error, retry, editor, edit, saved, close,
    deleting, deleteError, remove, notice } = state;

  return <section className="goal-card" id="career-goal" aria-label="Career goal">
    <div className="card-topline"><span>02 / DESTINATION</span>
      <span className="edit-label">{loading ? "LOADING" : error ? "OFFLINE" : goal?.status.toUpperCase() ?? "NOT SET UP"}</span>
    </div>
    {loading ? <p role="status" className="goal-copy">Loading career goal…</p> : error ? <>
      <p role="alert" className="goal-error">{error}</p>
      <button className="primary-button" onClick={retry}>Retry</button>
    </> : <>
      {goal ? <GoalSummary goal={goal} /> : <>
        <div className="goal-icon"><Target size={20} /></div>
        <h2 className="goal-heading">Define your<br />next move.</h2>
        <p className="goal-copy">Choose a role, a target date and the time you can set aside each week.</p>
      </>}
      <button disabled={deleting} className="primary-button" onClick={() => edit()}>
        {open ? "Edit goal" : goal ? "Set a new goal" : "Configure career goal"} <ArrowUpRight size={16} />
      </button>
      {goal && <button className="goal-delete" disabled={deleting} onClick={() => remove(goal)}>Delete goal</button>}
      {goals.length > 1 && <details className="goal-history">
        <summary>Previous goals ({goals.length - 1})</summary>
        {goals.slice(1).map((item) => <article key={item.id}>
          <span className="edit-label">{item.status.toUpperCase()}</span>
          <GoalSummary goal={item} />
          <button className="goal-delete" disabled={deleting} onClick={() => remove(item)}>Delete previous goal</button>
        </article>)}
      </details>}
      {deleteError && <p role="alert" className="goal-error">{deleteError}</p>}
      <p role="status" className="goal-notice">{notice}</p>
      {editor && <GoalEditor goal={open ? goal : null} selected={editor.selected} close={close} saved={saved} />}
    </>}
  </section>;
}
