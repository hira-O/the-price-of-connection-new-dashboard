"use client";
import { useEffect, useState } from "react";
import { getJSON } from "@/lib/api";
import type { Methods, Quality } from "@/lib/types";
import { DetailPanel } from "./Blocks";

const STATUS = { pass: ["✓", "Passed"], fixed: ["↻", "Fixed"], warn: ["!", "Warning"] } as const;
const AUDIT_CLASS: Record<string, string> = {
  "Fully implemented": "ok", "Partially implemented": "part", "Missing": "miss", "Requires data validation": "val",
};

function QualityTable() {
  const [q, setQ] = useState<Quality | null>(null);
  const [show, setShow] = useState<"" | "pass" | "fixed" | "warn">("");
  useEffect(() => { getJSON<Quality>("quality").then(setQ); }, []);
  if (!q) return <p className="muted">Loading checks</p>;
  const order = { fixed: 0, warn: 1, pass: 2 };
  return (
    <>
      <div className="row-tools">
        <span>{q.checks.length} checks: {q.summary.pass} passed, {q.summary.fixed} fixed, {q.summary.warn} warnings</span>
        <select className="tb" value={show} onChange={(e) => setShow(e.target.value as typeof show)} aria-label="Filter checks">
          <option value="">All checks</option><option value="fixed">Fixed</option><option value="warn">Warnings</option><option value="pass">Passed</option>
        </select>
      </div>
      <div className="tbl tbl-tall">
        <table>
          <thead><tr><th>Status</th><th>Area</th><th>Check</th><th>Found</th><th>Action</th></tr></thead>
          <tbody>{q.checks.filter((c) => !show || c.status === show).sort((a, b) => order[a.status] - order[b.status]).map((c, i) => (
            <tr key={i}><td><span className={`st st-${c.status}`}><i>{STATUS[c.status][0]}</i>{STATUS[c.status][1]}</span></td>
              <td>{c.area}</td><td>{c.check}</td><td>{c.found}</td><td>{c.action}</td></tr>))}</tbody>
        </table>
      </div>
    </>
  );
}

const TABS = [
  { id: "pipeline", label: "Six stages" },
  { id: "stats", label: "Statistical analysis" },
  { id: "numbers", label: "How to read the numbers" },
  { id: "audit", label: "Proposal audit" },
  { id: "quality", label: "Quality checks" },
  { id: "sources", label: "Sources and lectures" },
] as const;

export default function MethodsPage({ m }: { m: Methods }) {
  const [tab, setTab] = useState<(typeof TABS)[number]["id"]>("pipeline");
  return (
    <article className="dash methods">
      <header className="dash-h">
        <div className="dash-t"><p className="kicker">Methods</p><h2>{m.title}</h2><p className="dash-q">From raw catalogue to chart, and how every number was checked.</p></div>
      </header>
      <div className="mtabs" role="tablist">
        {TABS.map((t) => <button key={t.id} role="tab" aria-selected={tab === t.id} className="mtab" onClick={() => setTab(t.id)}>{t.label}</button>)}
      </div>
      <div className="mpanel card" role="tabpanel">
        {tab === "pipeline" && (
          <ol className="stages">
            {m.stages.map((s) => (
              <li key={s.n} className="stage">
                <span className="ch-n">{String(s.n).padStart(2, "0")}</span>
                <div><b>{s.title}</b><p>{s.summary}</p>
                  {s.details ? <ul>{s.details.map((d) => <li key={d}>{d}</li>)}</ul> : <p className="muted">See the Statistical analysis tab.</p>}</div>
              </li>
            ))}
          </ol>
        )}
        {tab === "stats" && (
          <div className="techs">
            {m.techniques.map((t) => (
              <div key={t.name} className="tech">
                <h4>{t.name}</h4>
                <dl><dt>Variables</dt><dd>{t.variables}</dd><dt>Why</dt><dd>{t.why}</dd><dt>Result</dt><dd>{t.result}</dd></dl>
                {t.figure && <DetailPanel d={{ title: "Show the chart", figure: t.figure }} />}
              </div>
            ))}
          </div>
        )}
        {tab === "numbers" && (
          <div className="tbl"><table className="cons">
            <thead><tr><th>Topic</th><th>Numbers</th><th>Status</th><th>Explanation</th></tr></thead>
            <tbody>{m.consistency.map((c) => <tr key={c.topic}><td><b>{c.topic}</b></td><td className="num">{c.numbers}</td><td>{c.status}</td><td>{c.text}</td></tr>)}</tbody>
          </table></div>
        )}
        {tab === "audit" && (
          <div className="tbl"><table className="audit">
            <thead><tr><th>Research question (approved proposal)</th><th>Status</th><th>Where</th><th>Note</th></tr></thead>
            <tbody>{m.audit.map((a) => (
              <tr key={a.q}><td><b>{a.q}</b></td><td><span className={`badge badge-${AUDIT_CLASS[a.status] || "val"}`}>{a.status}</span></td><td>{a.where}</td><td>{a.note}</td></tr>
            ))}</tbody>
          </table></div>
        )}
        {tab === "quality" && <QualityTable />}
        {tab === "sources" && (
          <div className="two">
            <div><h4>Data sources</h4><ul>{m.sources.map((s) => <li key={s.name}><b>{s.name}</b>: {s.use}</li>)}</ul></div>
            <div><h4>Where each DS 360 lecture is applied</h4><ul>{m.lectures.map((l) => <li key={l.lecture}><b>{l.lecture}</b>: {l.use}</li>)}</ul></div>
          </div>
        )}
      </div>
    </article>
  );
}
