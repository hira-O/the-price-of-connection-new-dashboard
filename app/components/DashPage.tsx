"use client";
import { useEffect, useState } from "react";
import type { CardT, Chapter, DashPageT } from "@/lib/types";
import { Figure, InfoTip, Lazy, Stats, Body } from "./Blocks";
import PakistanTable from "./PakistanTable";
import Slicers from "./Slicers";

/** Pop-up with a card's caution note, method detail and extra charts, so the dashboard itself stays one screen. */
function DetailsModal({ c, onClose }: { c: CardT; onClose: () => void }) {
  useEffect(() => {
    const k = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [onClose]);
  return (
    <div className="modal-bg" onClick={onClose}>
      <div className="modal" role="dialog" aria-modal="true" aria-label={`Details: ${c.visual?.title}`} onClick={(e) => e.stopPropagation()}>
        <header><h4>{c.visual?.title}</h4><button className="tb" onClick={onClose} autoFocus>Close</button></header>
        {c.finding && <p className="finding"><b>Key finding</b>{c.finding}</p>}
        {c.note && <p className={`note note-${c.note.kind}`}><b>Read with care</b>{c.note.text}</p>}
        {c.details.map((d) => (
          <section key={d.title} className="modal-sec">
            <h5>{d.title}</h5>
            {d.body && <ul>{d.body.map((b) => <li key={b}>{b}</li>)}</ul>}
            {d.figure && <Figure v={d.figure} />}
            {d.table && <div className="modal-tbl"><PakistanTable /></div>}
          </section>
        ))}
      </div>
    </div>
  );
}

function Card({ c }: { c: CardT }) {
  const [open, setOpen] = useState(false);
  if (c.kind === "text") {
    return (
      <section className={`card card-text tone-${c.tone}`} style={{ gridArea: c.area }}>
        <h4>{c.title}</h4>
        <ul>{c.body?.map((b) => <li key={b}>{b}</li>)}</ul>
      </section>
    );
  }
  const v = c.visual!;
  const d = v.design;
  const more = c.details.length > 0 || !!c.note;
  return (
    <section className={`card card-${v.size}`} style={{ gridArea: c.area }} aria-labelledby={`t-${v.id}`}>
      <header className="card-h">
        <div>
          <h4 id={`t-${v.id}`}>{v.title}</h4>
          {v.subtitle && <p>{v.subtitle}</p>}
        </div>
        <div className="card-tools">
          {d && <InfoTip label="Why this chart" text={`${d.category}. Data: ${d.what}. Task: ${d.why}. Encoding: ${d.how}`} />}
          {more && <button className={`tb more-btn${c.note ? " warn" : ""}`} onClick={() => setOpen(true)}>{c.note ? "Read with care" : "Details"}</button>}
        </div>
      </header>
      <Lazy className="card-b"><Body id={v.id} /></Lazy>
      <footer className="card-f">
        {c.finding && <p className="cap">{c.finding}</p>}
        <span className="src">Source: {v.source}</span>
      </footer>
      {open && <DetailsModal c={c} onClose={() => setOpen(false)} />}
    </section>
  );
}

export default function DashPage({ ch, p }: { ch: Chapter; p: DashPageT }) {
  const i = ch.pages.findIndex((x) => x.id === p.id);
  return (
    <article className="dash">
      <header className="dash-h">
        <div className="dash-t">
          <p className="kicker">Chapter {ch.n} · {ch.tab} · {i + 1} of {ch.pages.length}</p>
          <h2>{p.title}</h2>
          <p className="dash-q">{ch.question}</p>
        </div>
        <Stats stats={p.stats} />
      </header>
      {ch.filters && ch.pages[0]?.id === p.id && <Slicers page={ch.id} />}
      <div className="dash-grid" style={{ gridTemplateAreas: p.grid.map((r) => `"${r}"`).join(" "), gridTemplateRows: p.rows, gridTemplateColumns: `repeat(${p.grid[0].split(" ").length}, minmax(0, 1fr))` }}>
        {p.cards.map((c) => <Card key={c.visual?.id || c.title} c={c} />)}
      </div>
      <footer className="dash-f">
        <p><b>Takeaway</b>{p.takeaway}</p>
        <a className="next" href={`#${p.next.id}`}>{p.next.label}<i aria-hidden>→</i></a>
      </footer>
    </article>
  );
}
