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

export default function MethodsPage({ m }: { m: Methods }) {
  return (
    <article className="chapter methods">
      <header className="ch-h">
        <p className="kicker">Methods</p>
        <h2>{m.title}</h2>
        <p className="ch-q">{m.question}</p>
      </header>

      <ol className="stages">
        {m.stages.map((s) => (
          <li key={s.n} className="stage">
            <details>
              <summary><span className="ch-n">{String(s.n).padStart(2, "0")}</span><b>{s.title}</b><small>{s.summary}</small></summary>
              <div className="more-b">
                {s.details && <ul>{s.details.map((d) => <li key={d}>{d}</li>)}</ul>}
                {s.techniques && (
                  <div className="techs">
                    {m.techniques.map((t) => (
                      <div key={t.name} className="tech">
                        <h4>{t.name}</h4>
                        <dl>
                          <dt>Variables</dt><dd>{t.variables}</dd>
                          <dt>Why</dt><dd>{t.why}</dd>
                          <dt>Result</dt><dd>{t.result}</dd>
                        </dl>
                        {t.figure && <DetailPanel d={{ title: "Show the chart", figure: t.figure }} />}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </details>
          </li>
        ))}
      </ol>

      <section className="sec" aria-labelledby="h-numbers">
        <header className="sec-h"><h3 id="h-numbers">How to read the numbers</h3><p>Figures that look alike but measure different things, and how each was checked.</p></header>
        <div className="tbl">
          <table className="cons">
            <thead><tr><th>Topic</th><th>Numbers</th><th>Status</th><th>Explanation</th></tr></thead>
            <tbody>{m.consistency.map((c) => <tr key={c.topic}><td><b>{c.topic}</b></td><td className="num">{c.numbers}</td><td>{c.status}</td><td>{c.text}</td></tr>)}</tbody>
          </table>
        </div>
      </section>

      <section className="sec" aria-labelledby="h-audit">
        <header className="sec-h"><h3 id="h-audit">Proposal audit</h3><p>Each research question from the approved proposal, and where it is answered.</p></header>
        <div className="tbl">
          <table className="audit">
            <thead><tr><th>Research question</th><th>Status</th><th>Where</th><th>Note</th></tr></thead>
            <tbody>{m.audit.map((a) => (
              <tr key={a.q}><td><b>{a.q}</b></td><td><span className={`badge badge-${AUDIT_CLASS[a.status] || "val"}`}>{a.status}</span></td><td>{a.where}</td><td>{a.note}</td></tr>
            ))}</tbody>
          </table>
        </div>
      </section>

      <div className="mores">
        <details className="more"><summary>All data quality checks</summary><div className="more-b"><QualityTable /></div></details>
        <details className="more"><summary>Data sources</summary><div className="more-b"><ul>{m.sources.map((s) => <li key={s.name}><b>{s.name}</b>: {s.use}</li>)}</ul></div></details>
        <details className="more"><summary>Where each DS 360 lecture is applied</summary><div className="more-b"><ul>{m.lectures.map((l) => <li key={l.lecture}><b>{l.lecture}</b>: {l.use}</li>)}</ul></div></details>
      </div>
    </article>
  );
}
