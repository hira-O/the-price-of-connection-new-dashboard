"use client";
import type { Conclusion } from "@/lib/types";
import { Figure } from "./Blocks";

export default function ConclusionPage({ c }: { c: Conclusion }) {
  return (
    <article className="chapter conclusion">
      <header className="ch-h">
        <p className="kicker">Conclusion</p>
        <h2>{c.title}</h2>
      </header>
      <ol className="end-findings">
        {c.findings.map((f) => (
          <li key={f.n}><span className="ch-n">{String(f.n).padStart(2, "0")} · {f.title}</span><b>{f.value}</b><p>{f.text}</p></li>
        ))}
      </ol>
      <section className="sec sec-wide"><div className="figs figs-wide"><Figure v={c.visual} /></div></section>
      <section className="sec limits" aria-labelledby="h-limits">
        <header className="sec-h"><h3 id="h-limits">What this research cannot show</h3></header>
        <ul>{c.limits.map((l) => <li key={l}>{l}</li>)}</ul>
      </section>
      <blockquote className="final">{c.message}</blockquote>
      <footer className="ch-end"><a className="next" href="#methods">How the evidence was produced: Methods<i aria-hidden>→</i></a></footer>
    </article>
  );
}
