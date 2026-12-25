"use client";

import dynamic from "next/dynamic";
import { motion } from "framer-motion";
import { Activity, ArrowUpRight, BookOpen, BrainCircuit, BriefcaseBusiness, CalendarDays, ChevronRight, CirclePlay, Command, Compass, Flame, Gauge, Layers3, Sparkles, Target, Zap } from "lucide-react";

const CareerOrbit = dynamic(() => import("@/components/career-orbit"), {
  ssr: false,
  loading: () => <div className="orbit-fallback">Mapping your trajectory…</div>,
});

const tasks = [
  { time: "09:00", title: "Two pointers · DSA practice", detail: "2 problems · Medium", tag: "FOCUS", icon: BrainCircuit },
  { time: "11:00", title: "Computer networks · TCP", detail: "Concept review · 45 min", tag: "LEARN", icon: Layers3 },
  { time: "16:30", title: "Build · API rate limiter", detail: "Implement + write tests", tag: "BUILD", icon: BriefcaseBusiness },
];

export default function Dashboard() {
  return <main className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Command size={19} /></div><span>trajectory<span className="brand-period">.</span></span></div>
      <div className="workspace-label">WORKSPACE</div>
      <nav className="nav-list">
        <a className="nav-item active"><Compass size={17} /> Overview <span className="nav-indicator" /></a>
        <a className="nav-item"><Target size={17} /> Career map</a>
        <a className="nav-item"><BookOpen size={17} /> Learning path</a>
        <a className="nav-item"><Gauge size={17} /> Assessments</a>
        <a className="nav-item"><Activity size={17} /> Interview lab</a>
      </nav>
      <div className="sidebar-bottom">
        <div className="streak-card"><div className="streak-icon"><Flame size={16} /></div><div><strong>Build your rhythm</strong><span>Your first session starts here.</span></div></div>
        <div className="profile"><div className="avatar">Y</div><div><strong>Your workspace</strong><span>Personal edition</span></div><span className="profile-dots">···</span></div>
      </div>
    </aside>

    <section className="main-panel">
      <header className="topbar"><div className="breadcrumb">WORKSPACE <span>/</span> OVERVIEW</div><div className="top-actions"><span className="local-pill"><span /> LOCAL MODE</span><button className="icon-button" aria-label="Notifications"><Activity size={17} /></button><div className="mini-avatar">Y</div></div></header>

      <div className="content-wrap">
        <motion.section className="welcome-row" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55 }}>
          <div><div className="eyebrow"><span className="eyebrow-line" /> YOUR NEXT CHAPTER STARTS WITH CLARITY</div><h1>Make your ambition<br /><span>measurable.</span></h1><p className="welcome-copy">A clear view of the destination. A deliberate path to get there.<br className="desktop-break" /> Your career, treated like a system you can improve.</p></div>
          <div className="date-block"><span>FRIDAY, DECEMBER 25</span><strong>01<span> / </span>01</strong><small>DAY ONE · THE BASELINE</small></div>
        </motion.section>

        <section className="hero-grid">
          <motion.div className="orbit-card" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.12, duration: 0.6 }}>
            <div className="card-topline"><span>01 / YOUR CAREER CONSTELLATION</span><span className="live-dot">● LIVE MODEL</span></div>
            <div className="orbit-title"><h2>One goal.<br /><em>Connected skills.</em></h2><p>Explore the system<br />behind your next role.</p></div>
            <CareerOrbit />
            <div className="orbit-legend"><span><i className="legend-purple" /> Core capabilities</span><span><i className="legend-mint" /> Supporting skills</span><span className="drag-hint">DRAG TO EXPLORE ↗</span></div>
          </motion.div>

          <motion.div className="goal-card" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.22, duration: 0.6 }}>
            <div className="card-topline"><span>02 / DESTINATION</span><span className="edit-label">NOT SET UP</span></div>
            <div className="goal-icon"><Target size={20} /></div>
            <div className="goal-heading">Define your<br />next move.</div>
            <p className="goal-copy">Start with a role, not a random list of technologies. We&apos;ll map the market and work backwards from there.</p>
            <button className="primary-button">Configure career goal <ArrowUpRight size={16} /></button>
            <div className="goal-foot"><span>CAREER INTELLIGENCE</span><span>01 — 09</span></div>
          </motion.div>
        </section>

        <section className="section-heading"><div><div className="eyebrow">THE OPERATING RHYTHM</div><h2>Progress is a practice.</h2></div><span className="section-note">A system for learning, building and proving.</span></section>
        <section className="metric-grid">
          <div className="metric-card"><div className="metric-head"><span>SKILL SIGNAL</span><BrainCircuit size={17} /></div><strong>—<small> / 100</small></strong><p>Baseline assessment pending</p><div className="metric-track"><i style={{ width: "0%" }} /></div></div>
          <div className="metric-card"><div className="metric-head"><span>WEEKLY MOMENTUM</span><Zap size={17} /></div><strong>0<small> hrs</small></strong><p>Learning time this week</p><div className="metric-track"><i style={{ width: "0%" }} /></div></div>
          <div className="metric-card"><div className="metric-head"><span>CAREER READINESS</span><Gauge size={17} /></div><strong>—<small> / 100</small></strong><p>Waiting for your first evidence</p><div className="metric-track"><i style={{ width: "0%" }} /></div></div>
        </section>

        <section className="bottom-grid">
          <div className="schedule-card"><div className="card-heading"><div><div className="eyebrow">TODAY&apos;S EXECUTION</div><h3>Your focus queue</h3></div><button className="text-button">VIEW PLAN <ChevronRight size={14} /></button></div>
            <div className="empty-state"><div className="empty-icon"><CalendarDays size={19} /></div><div><strong>Your first plan is waiting.</strong><p>Set a career goal and available hours to generate a realistic starting plan.</p></div></div>
            <div className="task-list">{tasks.map((task) => <div className="task-row" key={task.title}><span className="task-time">{task.time}</span><div className="task-icon"><task.icon size={16} /></div><div className="task-info"><strong>{task.title}</strong><span>{task.detail}</span></div><span className="task-tag">{task.tag}</span><ChevronRight size={15} className="task-chevron" /></div>)}</div>
          </div>
          <div className="insight-card"><div className="card-topline"><span>THE PRINCIPLE</span><Sparkles size={16} /></div><div className="insight-mark">“</div><h3>Activity is not<br />the same as <em>ability.</em></h3><p>Trajectory tracks what you can demonstrate, not just what you have watched or marked complete.</p><div className="insight-bottom"><span>HOW WE MEASURE PROGRESS</span><ArrowUpRight size={16} /></div></div>
        </section>
        <footer className="footer"><span>TRAJECTORY / PERSONAL CAREER INTELLIGENCE</span><span><CirclePlay size={13} /> BUILT TO BE TESTED IN THE REAL WORLD</span></footer>
      </div>
    </section>
  </main>;
}
