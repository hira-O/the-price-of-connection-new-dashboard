"use client";
import type { Chapter } from "@/lib/types";
import { SectionBlock, Stats } from "./Blocks";
import Slicers from "./Slicers";

export default function ChapterPage({ c }: { c: Chapter }) {
  return (
    <article className="chapter">
      <header className="ch-h">
        <p className="kicker">Chapter {c.n} · {c.tab}</p>
        <h2>{c.title}</h2>
        <p className="ch-q">{c.question}</p>
        {c.filters && <Slicers page={c.id} />}
      </header>
      <Stats stats={c.stats} />
      <nav className="toc" aria-label="In this chapter">
        {c.sections.map((s, i) => <a key={s.id} href={`#${c.id}/${s.id}`}><span>{i + 1}</span>{s.title}</a>)}
      </nav>
      {c.sections.map((s) => <SectionBlock key={s.id} s={s} />)}
      <footer className="ch-end">
        <p className="takeaway"><b>Takeaway</b>{c.takeaway}</p>
        <a className="next" href={`#${c.next.id}`}>{c.next.label}<i aria-hidden>→</i></a>
      </footer>
    </article>
  );
}
