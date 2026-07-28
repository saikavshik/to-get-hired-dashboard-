import React, { useState, useEffect } from 'react';
import { KpiCard } from '../components/KpiCard';
import { LinkCard } from '../components/LinkCard';
import { ResourceLinkGrid } from '../components/ResourceLinkGrid';
import { workspaceUrl } from '../lib/workspaceUrl';

const PREP_STORAGE = 'interview-prep-progress-v1';

export default function InterviewPrep({ data }) {
  const prep = data?.interviewPrep ?? {};
  const links = data?.links ?? {};
  const [progress, setProgress] = useState({ reviewed: 0, mocksDone: 0, weakAreas: '' });
  const [timerSec, setTimerSec] = useState(0);
  const [timerOn, setTimerOn] = useState(false);

  useEffect(() => {
    try {
      const saved = localStorage.getItem(PREP_STORAGE);
      if (saved) setProgress(JSON.parse(saved));
    } catch { /* ignore */ }
  }, []);

  useEffect(() => {
    if (!timerOn) return undefined;
    const t = setInterval(() => setTimerSec((s) => s + 1), 1000);
    return () => clearInterval(t);
  }, [timerOn]);

  const save = (next) => {
    setProgress(next);
    localStorage.setItem(PREP_STORAGE, JSON.stringify(next));
  };

  const printPdf = () => {
    window.open(links.questionBank || workspaceUrl('question bank interview prep/AI_GTM_Growth_Operator_Question_Bank.md'), '_blank');
  };

  const formatTimer = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

  return (
    <>
      <div className="panel">
        <h2>Interview Prep</h2>
        <p className="sub">Target {prep.targetScore} · Pass {prep.passThreshold}</p>
        <div className="kpi-grid">
          <KpiCard value={prep.questionsTotal ?? 0} label="MCQs" />
          <KpiCard value={progress.reviewed} label="Reviewed" />
          <KpiCard value={progress.mocksDone} label="Mocks" />
          <KpiCard value={formatTimer(timerSec)} label="Mock timer" />
        </div>
        <div className="btn-row">
          <button type="button" className="btn btn-primary" onClick={() => setTimerOn((v) => !v)}>
            {timerOn ? 'Pause timer' : 'Start 45-min mock'}
          </button>
          <button type="button" className="btn btn-ghost" onClick={printPdf}>Open question bank (print to PDF)</button>
          <button type="button" className="btn btn-ghost" onClick={() => window.print()}>Print this page</button>
        </div>
      </div>

      <div className="panel">
        <h2>14-Day Study Plan</h2>
        <div className="process-steps">
          {[
            { n: '1–3', t: 'Mock A+B', d: '45 min, ≥ 40' },
            { n: '4–6', t: 'Domain MCQs', d: '90%+' },
            { n: '7–8', t: 'Aptitude', d: 'Zero errors' },
            { n: '9–11', t: 'STAR', d: 'Record answers' },
            { n: '12–14', t: 'Blind retake', d: '≥ 47/50' },
          ].map((s) => (
            <div key={s.n} className="step">
              <div className="step-num">{s.n}</div>
              <strong>{s.t}</strong>
              <span>{s.d}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Progress Tracker</h2>
        <div className="grid-2">
          <label>
            Questions reviewed
            <input type="number" min={0} value={progress.reviewed} onChange={(e) => save({ ...progress, reviewed: parseInt(e.target.value, 10) || 0 })} />
          </label>
          <label>
            Mock interviews
            <input type="number" min={0} value={progress.mocksDone} onChange={(e) => save({ ...progress, mocksDone: parseInt(e.target.value, 10) || 0 })} />
          </label>
        </div>
        <label style={{ display: 'block', marginTop: '1rem' }}>
          Weak areas
          <textarea value={progress.weakAreas} onChange={(e) => save({ ...progress, weakAreas: e.target.value })} />
        </label>
      </div>

      <div className="panel">
        <h2>Interview Prep Websites</h2>
        <p className="sub">10 sites to ace interviews — URLs verified 27 Jul 2026</p>
        <ResourceLinkGrid items={prep.sites ?? data?.hiringResources?.interviewPrepSites ?? []} />
      </div>

      <div className="panel">
        <LinkCard href={links.questionBank || workspaceUrl('question bank interview prep/AI_GTM_Growth_Operator_Question_Bank.md')} title="Full Question Bank" desc="50-MCQ mock papers + domain sections" external />
      </div>
    </>
  );
}
