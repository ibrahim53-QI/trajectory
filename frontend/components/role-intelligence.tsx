import type { Role, useCatalog } from "@/lib/catalog";
import "./role-intelligence.css";

interface Props {
  catalog: ReturnType<typeof useCatalog>;
  targetId?: string | null;
  canSelect: boolean;
  onSelect: (role: Role) => void;
}

export default function RoleIntelligence({ catalog, targetId, canSelect, onSelect }: Props) {
  const { roles, skills, selected, choose } = catalog;
  return <section id="roles" aria-labelledby="role-heading">
    <div className="section-heading">
      <div><div className="eyebrow">03 / ROLE INTELLIGENCE</div>
        <h2 id="role-heading">Explore career roles</h2></div>
    </div>
    <p>These curated examples suggest skills to practise. Actual requirements vary by employer. No job postings were used.</p>
    {roles.error ? <div role="alert">{roles.error} <button onClick={roles.retry}>Retry roles</button></div>
      : !roles.data ? <p role="status">Loading roles…</p>
      : !selected ? <p>No roles available yet.</p>
      : <div className="role-layout">
        <div className="role-list" role="group" aria-label="Available roles">
          {roles.data.map((role) => <button key={role.id} aria-pressed={role.id === selected.id}
            onClick={() => choose(role.id)}>
            {role.name}
            {role.id === targetId && <small>Current target</small>}
          </button>)}
        </div>
        <article className="schedule-card">
          <div className="eyebrow">{selected.category}</div>
          <h3>{selected.name}</h3>
          <p>{selected.description}</p>
          {selected.id === targetId ? <>
            <p className="role-target">Linked to your current goal</p>
            <a className="profile-link" href="#skills">Compare my skills ↓</a>
          </>
            : <button className="primary-button" disabled={!canSelect} onClick={() => onSelect(selected)}>Use as target role</button>}
          <div aria-live="polite">
            {skills.error ? <div role="alert">{skills.error} <button onClick={skills.retry}>Retry skills</button></div>
              : !skills.data ? <p>Loading skills…</p>
              : !skills.data.length ? <p>No skills mapped to this role yet.</p>
              : <>
                <h4>Skills for this role</h4>
                <p>Priority suggests what to practise first. The level describes the example role’s expectations.</p>
                <ul>{skills.data.map(({ skill, importance, proficiency_level, is_required }) =>
                  <li key={skill.id}>
                    <div><strong>{skill.name}</strong><p>{skill.description}</p></div>
                    <div className="role-tags">
                      <span className={is_required ? "required" : "optional"}>{is_required ? "Required" : "Optional"}</span>
                      <span>{importance} priority</span><span>{proficiency_level} level</span>
                    </div>
                  </li>)}</ul>
              </>}
          </div>
        </article>
      </div>}
  </section>;
}
