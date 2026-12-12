"use client";
import { useCallback, useEffect, useState } from "react";
import { getJSON } from "@/lib/api";
import { FilterProvider } from "@/lib/filters";
import type { Story } from "@/lib/types";
import DashPage from "./DashPage";
import ConclusionPage from "./ConclusionPage";
import MethodsPage from "./MethodsPage";
import Overview from "./Overview";

// Links to the old pages keep working: each old page now lives inside a chapter.
const ALIAS: Record<string, string> = {
  home: "overview", space: "crowding", connected: "connectivity", reduction: "methods",
};

function readHash(): { page: string; sec?: string } {
  let h = decodeURIComponent(window.location.hash.slice(1)) || "overview";
  if (ALIAS[h]) h = ALIAS[h];
  const [page, sec] = h.split("/");
  return { page, sec };
}

export default function Dashboard() {
  const [story, setStory] = useState<Story | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [route, setRoute] = useState<{ page: string; sec?: string }>({ page: "overview" });
  const [menu, setMenu] = useState(false);

  useEffect(() => { getJSON<Story>("story").then(setStory).catch((e) => setErr(String(e.message || e))); }, []);
  useEffect(() => {
    const read = () => { setRoute(readHash()); setMenu(false); };
    read();
    window.addEventListener("hashchange", read);
    return () => window.removeEventListener("hashchange", read);
  }, []);

  // scroll to the top on a new page, or to the section named after the slash
  useEffect(() => {
    if (!story) return;
    const t = setTimeout(() => {
      const el = route.sec && document.getElementById(`s-${route.sec}`);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      else window.scrollTo({ top: 0 });
    }, 30);
    return () => clearTimeout(t);
  }, [route, story]);

  const ids = story ? ["overview", ...story.chapters.flatMap((c) => c.pages.map((p) => p.id)), "conclusion", "methods"] : [];
  const go = useCallback((id: string) => { window.location.hash = id; }, []);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest("input,select,textarea,summary,button")) return;
      const i = ids.indexOf(route.page);
      if (e.key === "ArrowRight" && ids[i + 1]) go(ids[i + 1]);
      if (e.key === "ArrowLeft" && i > 0) go(ids[i - 1]);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [ids, route.page, go]);

  if (err) return <div className="boot err">Could not load the story data: {err}. Run <code>python -m backend.export_static</code>.</div>;
  if (!story) return <div className="boot">Loading</div>;

  const chapter = story.chapters.find((c) => c.pages.some((p) => p.id === route.page));
  const dpage = chapter?.pages.find((p) => p.id === route.page);
  const known = ids.includes(route.page);

  return (
    <FilterProvider key={route.page}>
      <div className="shell">
        <header className="top">
          <a className="brand" href="#overview" aria-label={`${story.title}, overview`}>
            <svg viewBox="0 0 32 32" aria-hidden><circle cx="16" cy="16" r="6.5" fill="#4c9bff" /><ellipse cx="16" cy="16" rx="14" ry="5" fill="none" stroke="#8ea3bd" strokeWidth="1.2" transform="rotate(-28 16 16)" /><circle cx="28.2" cy="10" r="2" fill="#e6ebf2" /></svg>
            <b>{story.title}</b>
          </a>
          <button className="menu-b" aria-expanded={menu} aria-controls="nav" onClick={() => setMenu(!menu)}>{menu ? "Close" : "Chapters"}</button>
          <nav id="nav" className={`nav${menu ? " open" : ""}`} aria-label="Pages">
            <a href="#overview" aria-current={route.page === "overview" ? "page" : undefined}>Overview</a>
            {story.chapters.map((c) => (
              <div key={c.id} className={`nav-g${chapter?.id === c.id ? " on" : ""}`}>
                <span className="nav-c"><i>{c.n}</i>{c.tab}</span>
                {c.pages.map((p) => <a key={p.id} href={`#${p.id}`} aria-current={p.id === route.page ? "page" : undefined}>{p.tab}</a>)}
              </div>
            ))}
            <a href="#conclusion" aria-current={route.page === "conclusion" ? "page" : undefined}>Conclusion</a>
            <a href="#methods" aria-current={route.page === "methods" ? "page" : undefined}>Methods</a>
          </nav>
        </header>
        <main className="main">
          {route.page === "overview" || !known ? <Overview story={story} />
            : chapter && dpage ? <DashPage key={dpage.id} ch={chapter} p={dpage} />
              : route.page === "conclusion" ? <ConclusionPage c={story.conclusion} />
                : <MethodsPage m={story.methods} />}
        </main>
        <footer className="foot">
          <span>{story.team}</span>
          <span>{story.course} · data as of {story.as_of.slice(0, 10)}</span>
        </footer>
      </div>
    </FilterProvider>
  );
}
