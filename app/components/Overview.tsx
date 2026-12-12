"use client";
import type { Story } from "@/lib/types";
import { Lazy, Stats } from "./Blocks";
import LiveGlobe from "./LiveGlobe";

/** The opening: the central question, four numbers, the live globe and the three chapters. */
export default function Overview({ story }: { story: Story }) {
  const o = story.overview;
  return (
    <div className="ov">
      <section className="ov-hero">
        <div className="ov-text">
          <p className="kicker">{o.kicker}</p>
          <h1>{o.question.split(". ")[0]}.<br /><span>{o.question.split(". ").slice(1).join(". ")}</span></h1>
          <p className="ov-lede">{o.lede}</p>
          <Stats stats={o.stats} big />
        </div>
        <div className="ov-globe" aria-label="Live 3D globe of every working satellite">
          <Lazy className="ov-globe-b"><LiveGlobe /></Lazy>
        </div>
      </section>
      <section className="ov-chapters" aria-labelledby="ov-ch">
        <h2 id="ov-ch" className="sr">The three chapters</h2>
        <ol>
          {o.chapters.map((c) => (
            <li key={c.id}>
              <a href={`#${c.id}`}><span className="ch-n">{String(c.n).padStart(2, "0")}</span><b>{c.title}</b><small>{c.line}</small><i aria-hidden>→</i></a>
            </li>
          ))}
        </ol>
        <p className="ov-link">{o.link}</p>
        <a className="cta" href={`#${o.chapters[0].id}`}>Begin with Chapter 1 →</a>
      </section>
    </div>
  );
}
