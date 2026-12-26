"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { motion } from "framer-motion";
import { Activity, ArrowUpRight, BookOpen, CalendarDays, CirclePlay, Command, Compass, Flame, Gauge, Sparkles, Target } from "lucide-react";
import GoalCard, { useGoals } from "./goal-card";

const CareerOrbit = dynamic(() => import("@/components/career-orbit"), {
  ssr: false,
  loading: () => <div className="orbit-fallback">Mapping your trajectory…</div>,
});

export default function Dashboard() {
  const goals = useGoals();

  return <main className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Command size={19} /></div><span>trajectory<span className="brand-period">.</span></span></div>
      <div className="workspace-label">WORKSPACE</div>
      <nav className="nav-list">
        <Link href="/" aria-label="Overview" className="nav-item active"><Compass size={17} /> Overview <span className="nav-indicator" /></Link>
        <a href="#career-goal" aria-label="Career goal" className="nav-item"><Target size={17} /> Career goal</a>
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
        </motion.section>

        <section className="hero-grid">
          <motion.div className="orbit-card" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.12, duration: 0.6 }}>
            <div className="card-topline"><span>01 / YOUR CAREER CONSTELLATION</span><span className="live-dot">SKILL MAP PREVIEW</span></div>
            <div className="orbit-title"><h2>One goal.<br /><em>Connected skills.</em></h2><p>Explore the system<br />behind your next role.</p></div>
            <CareerOrbit />
            <div className="orbit-legend"><span><i className="legend-purple" /> Core capabilities</span><span><i className="legend-mint" /> Supporting skills</span><span className="drag-hint">DRAG TO EXPLORE ↗</span></div>
          </motion.div>

          <GoalCard state={goals} />
        </section>

        <section className="bottom-grid">
          <div className="schedule-card"><div className="card-heading"><div><div className="eyebrow">TODAY&apos;S EXECUTION</div><h3>Your focus queue</h3></div></div>
            <div className="empty-state"><div className="empty-icon"><CalendarDays size={19} /></div><div><strong>No tasks scheduled.</strong><p>Learning plans and task tracking are not available yet.</p></div></div>
          </div>
          <div className="insight-card"><div className="card-topline"><span>THE PRINCIPLE</span><Sparkles size={16} /></div><div className="insight-mark">“</div><h3>Activity is not<br />the same as <em>ability.</em></h3><p>Practice is most useful when you can demonstrate what you learned.</p><div className="insight-bottom"><span>HOW WE MEASURE PROGRESS</span><ArrowUpRight size={16} /></div></div>
        </section>
        <footer className="footer"><span>TRAJECTORY / PERSONAL CAREER INTELLIGENCE</span><span><CirclePlay size={13} /> BUILT TO BE TESTED IN THE REAL WORLD</span></footer>
      </div>
    </section>
  </main>;
}
