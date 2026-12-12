"use client";
import type { Story } from "@/lib/types";
import { Lazy, Stats } from "./Blocks";
import LiveGlobe from "./LiveGlobe";

/** The opening dashboard: the central question, four numbers, the three chapters and the live globe. */
export default function Overview({ story }: { story: Story }) {
  const o = story.overview;
  const [a, ...b] = o.question.split(". ");
  return (
    <div className="ov">
      <div className="ov-left">
        <section className="ov-intro">
          <p className="kicker">{story.course}</p>
          <h1>{a}.<br /><span>{b.join(". ")}</span></h1>
          <p className="ov-lede">{o.lede}</p>
        </section>
        <Stats stats={o.stats} />
        <ol className="ov-ch" aria-label="The three chapters">
          {o.chapters.map((c) => (
            <li key={c.id}><a href={`#${c.id}`}><span className="ch-n">Chapter {c.n}</span><b>{c.title}</b><small>{c.line}</small><i>Open →</i></a></li>
          ))}
        </ol>
        <p className="ov-link">{o.link}</p>
      </div>
      <section className="ov-globe" aria-label="Live 3D globe of every working satellite">
        <Lazy className="ov-globe-b"><LiveGlobe /></Lazy>
      </section>
    </div>
  );
}
