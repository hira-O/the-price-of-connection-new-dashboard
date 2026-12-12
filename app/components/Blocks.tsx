"use client";
import { useEffect, useRef, useState, type ReactNode } from "react";
import type { Detail, Section, Stat, Visual } from "@/lib/types";
import CountUp from "./CountUp";
import LiveGlobe from "./LiveGlobe";
import PakistanLive from "./PakistanLive";
import PakistanTable from "./PakistanTable";
import PlotlyFigure from "./PlotlyFigure";

/** Small ⓘ button that shows secondary information on hover, focus or tap. */
export function InfoTip({ text, label = "More information" }: { text: string; label?: string }) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (!open) return;
    const close = (e: MouseEvent) => { if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false); };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, [open]);
  return (
    <span className="tip" ref={ref} onMouseEnter={() => setOpen(true)} onMouseLeave={() => setOpen(false)}>
      <button type="button" className="tip-b" aria-label={label} aria-expanded={open} onClick={() => setOpen(!open)}>i</button>
      {open && <span className="tip-t" role="tooltip">{text}</span>}
    </span>
  );
}

/** Mounts its children only once they come near the viewport, so a chapter with ten charts loads quickly. */
export function Lazy({ children, className }: { children: ReactNode; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (!ref.current || on) return;
    if (!("IntersectionObserver" in window)) { setOn(true); return; }
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { setOn(true); io.disconnect(); } }, { rootMargin: "400px 0px" });
    io.observe(ref.current);
    return () => io.disconnect();
  }, [on]);
  return <div ref={ref} className={className}>{on ? children : <div className="plot-wait">Loading chart</div>}</div>;
}

export function Stats({ stats, big }: { stats: Stat[]; big?: boolean }) {
  return (
    <dl className={`stats${big ? " stats-big" : ""}`}>
      {stats.map((s) => (
        <div key={s.label} className={`stat${s.tone === "pakistan" ? " stat-pk" : ""}`}>
          <dt className="stat-v"><CountUp value={s.value} /></dt>
          <dd className="stat-l">{s.label}{s.def && <InfoTip text={s.def} label={`What "${s.label}" means`} />}</dd>
        </div>
      ))}
    </dl>
  );
}

function MapFigure({ id }: { id: string }) {
  const [layers, setLayers] = useState({ cables: true, landing: true });
  const t = (k: keyof typeof layers) => setLayers({ ...layers, [k]: !layers[k] });
  return (
    <>
      <div className="overlay-tools">
        <button className="tb" aria-pressed={layers.cables} onClick={() => t("cables")}>Cables</button>
        <button className="tb" aria-pressed={layers.landing} onClick={() => t("landing")}>Landing points</button>
      </div>
      <PlotlyFigure id={id} layers={layers} />
    </>
  );
}

function RotateFigure({ id }: { id: string }) {
  const [on, setOn] = useState(false);
  return (
    <>
      <div className="overlay-tools"><button className="tb" aria-pressed={on} onClick={() => setOn(!on)}>{on ? "Stop rotating" : "Rotate"}</button></div>
      <PlotlyFigure id={id} rotate={on} />
    </>
  );
}

export function Body({ id }: { id: string }) {
  if (id === "space_globe") return <LiveGlobe />;
  if (id === "pk_live") return <PakistanLive />;
  if (id === "pk_table") return <PakistanTable />;
  if (id === "con_map") return <MapFigure id={id} />;
  if (id === "fut_debris3d" || id === "red_pca") return <RotateFigure id={id} />;
  return <PlotlyFigure id={id} />;
}

/** A chart: finding as the title, what is plotted as the subtitle, the source underneath.
 *  The ⓘ button shows the Lecture 7 rationale (what, why, how) for the chart. */
export function Figure({ v }: { v: Visual }) {
  const d = v.design;
  return (
    <figure className={`fig fig-${v.size || "md"}`} aria-labelledby={`t-${v.id}`}>
      <figcaption className="fig-h">
        <h4 id={`t-${v.id}`}>{v.title}</h4>
        <p>{v.subtitle}{d && <InfoTip label="Why this chart" text={`${d.category}. Data: ${d.what}. Task: ${d.why}. Encoding: ${d.how}`} />}</p>
      </figcaption>
      <Lazy className="fig-b">{<Body id={v.id} />}</Lazy>
      <p className="fig-s">Source: {v.source}</p>
    </figure>
  );
}

export function DetailPanel({ d }: { d: Detail }) {
  const [open, setOpen] = useState(false);
  return (
    <details className="more" onToggle={(e) => setOpen((e.target as HTMLDetailsElement).open)}>
      <summary>{d.title}</summary>
      <div className="more-b">
        {d.body && <ul>{d.body.map((b) => <li key={b}>{b}</li>)}</ul>}
        {d.figure && open && <Figure v={d.figure} />}
      </div>
    </details>
  );
}

export function SectionBlock({ s }: { s: Section }) {
  return (
    <section className={`sec sec-${s.layout}`} id={`s-${s.id}`} aria-labelledby={`h-${s.id}`}>
      <header className="sec-h">
        <h3 id={`h-${s.id}`}>{s.title}</h3>
        {s.lede && <p>{s.lede}</p>}
      </header>
      <div className={`figs figs-${s.layout}`}>
        {s.visuals.map((v) => <Figure key={v.id} v={v} />)}
      </div>
      {s.finding && <p className="finding"><b>Key finding</b>{s.finding}</p>}
      {s.note && <p className={`note note-${s.note.kind}`}><b>{s.note.kind === "caution" ? "Read with care" : "Note"}</b>{s.note.text}</p>}
      {(s.extra?.length || s.table || s.details?.length) ? (
        <div className="mores">
          {s.extra?.map((v) => <DetailPanel key={v.id} d={{ title: `Compare with peers: ${v.title}`, figure: v }} />)}
          {s.table && <details className="more"><summary>Table: Pakistan's working satellites</summary><div className="more-b"><PakistanTable /></div></details>}
          {s.details?.map((d) => <DetailPanel key={d.title} d={d} />)}
        </div>
      ) : null}
    </section>
  );
}
