"use client";
import type { Conclusion } from "@/lib/types";
import { Body, Lazy } from "./Blocks";

export default function ConclusionPage({ c }: { c: Conclusion }) {
  return (
    <article className="dash">
      <header className="dash-h">
        <div className="dash-t"><p className="kicker">Conclusion</p><h2>{c.title}</h2><p className="dash-q">{c.message}</p></div>
      </header>
      <div className="dash-grid end-grid">
        {c.findings.map((f) => (
          <section key={f.n} className="card end-f"><span className="ch-n">{String(f.n).padStart(2, "0")} · {f.title}</span><b>{f.value}</b><p>{f.text}</p></section>
        ))}
        <section className="card end-chart">
          <header className="card-h"><div><h4>{c.visual.title}</h4><p>{c.visual.subtitle}</p></div></header>
          <Lazy className="card-b"><Body id={c.visual.id} /></Lazy>
          <footer className="card-f"><span className="src">Source: {c.visual.source}</span></footer>
        </section>
        <section className="card card-text tone-caution end-lim">
          <h4>What this research cannot show</h4>
          <ul>{c.limits.map((l) => <li key={l}>{l}</li>)}</ul>
        </section>
      </div>
      <footer className="dash-f"><p className="final">{c.message}</p><a className="next" href="#methods">Methods<i aria-hidden>→</i></a></footer>
    </article>
  );
}
