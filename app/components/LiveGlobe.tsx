"use client";
import { useEffect, useRef, useState } from "react";
import { getJSON } from "@/lib/api";
import { GROUPS, useFilters } from "@/lib/filters";
import { loadPlotly, PLOT_CONFIG } from "@/lib/plotly";
import type { Fleet } from "@/lib/types";
import { buildSatrecs, clock, ecef, satellite, tick } from "./orbit";

function hasWebGL(): boolean {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl") || c.getContext("experimental-webgl"));
  } catch { return false; }
}

/** 3D globe of every working satellite. Earth and coastlines come from Python (space_globe); the satellites move
 *  here with SGP4. The legend doubles as the filter; drawing pauses when the globe is off screen or the tab is hidden. */
export default function LiveGlobe() {
  const el = useRef<HTMLDivElement>(null);
  const f = useFilters();
  const fref = useRef(f); fref.current = f;
  const [playing, setPlaying] = useState(true);
  const [far, setFar] = useState(false);
  const [pkOnly, setPkOnly] = useState(false);
  const opts = useRef({ far, pkOnly }); opts.current = { far, pkOnly };
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [colors, setColors] = useState<Record<string, string>>({});
  const [status, setStatus] = useState("Loading satellite orbits");
  const [stamp, setStamp] = useState("");
  const [noGL, setNoGL] = useState(false);
  const visible = useRef(true);
  const redraw = useRef<() => void>(() => {});

  useEffect(() => { clock.playing = playing; clock.speed = 60; }, [playing]);
  useEffect(() => { redraw.current(); }, [far, pkOnly, f.groups]);

  useEffect(() => {
    if (!hasWebGL()) { setNoGL(true); return; }
    let alive = true, timer: ReturnType<typeof setInterval> | undefined;
    const io = new IntersectionObserver((es) => { visible.current = es.some((e) => e.isIntersecting); });
    if (el.current) io.observe(el.current);
    Promise.all([loadPlotly(), getJSON<any>("figures/space_globe"), getJSON<Fleet>("fleet")]).then(([Plotly, base, F]) => { // eslint-disable-line @typescript-eslint/no-explicit-any
      if (!alive || !el.current) return;
      const recs = buildSatrecs(F);
      const meta = base.layout.meta;
      setColors(meta.groupColors);
      const c: Record<string, number> = {};
      meta.groups.forEach((g: string, i: number) => (c[g] = F.g.filter((x) => x === i).length));
      setCounts(c);
      const draw = (force = false) => {
        if (!el.current || document.hidden || (!visible.current && !force)) return;
        const date = tick(), gmst = satellite.gstime(date);
        const { groups } = fref.current, { far, pkOnly } = opts.current;
        const pts: Record<string, { x: number[]; y: number[]; z: number[]; text: string[] }> = {};
        meta.groups.forEach((g: string) => (pts[g] = { x: [], y: [], z: [], text: [] }));
        for (let i = 0; i < recs.length; i++) {
          const r = recs[i], g = meta.groups[F.g[i]];
          if (!r || !groups.has(g) || (pkOnly && !F.pk[i])) continue;
          const p = ecef(r, date, gmst);
          if (!p) continue;
          const o = pts[g]; o.x.push(p.x); o.y.push(p.y); o.z.push(p.z);
          o.text.push(`<b>${F.name[i]}</b><br>${F.c[i]} · ${F.reg[i]}<br>${F.alt[i].toLocaleString()} km · launched ${F.ly[i]}`);
        }
        const sats = meta.groups.map((g: string) => ({
          type: "scatter3d", mode: "markers", name: g, x: pts[g].x, y: pts[g].y, z: pts[g].z, text: pts[g].text, showlegend: false,
          marker: { size: g === "Other" ? 1.8 : 1.6, color: meta.groupColors[g], opacity: 0.9 }, hovertemplate: "%{text}<extra></extra>",
        }));
        const r = far ? meta.ranges.geo : meta.ranges.leo;
        const ax = (a: object) => ({ ...a, range: [-r, r] });
        const layout = { ...base.layout, scene: { ...base.layout.scene, xaxis: ax(base.layout.scene.xaxis), yaxis: ax(base.layout.scene.yaxis), zaxis: ax(base.layout.scene.zaxis) } };
        Plotly.react(el.current, [...base.data, ...sats], layout, { ...PLOT_CONFIG, displayModeBar: false });
        const n = sats.reduce((s: number, t: { x: number[] }) => s + t.x.length, 0);
        setStamp(`${date.toISOString().slice(0, 16).replace("T", " ")} UTC`);
        setStatus(`${n.toLocaleString()} satellites shown${pkOnly ? " · only those that cross Pakistan" : ""}`);
      };
      redraw.current = () => draw(true);
      clock.last = performance.now();
      draw(true);
      timer = setInterval(() => draw(), 700);
    }).catch((e) => setStatus(`Could not load: ${e.message}`));
    return () => { alive = false; io.disconnect(); if (timer) clearInterval(timer); };
  }, []);

  if (noGL) return <div className="plot-wait">The 3D globe needs WebGL, which this browser has turned off. The charts in each chapter still work.</div>;

  return (
    <div className="globe">
      <div className="overlay-tools">
        <button className="tb" aria-pressed={!playing} onClick={() => setPlaying(!playing)}>{playing ? "Pause" : "Play"}</button>
        <button className="tb" aria-pressed={far} onClick={() => setFar(!far)}>{far ? "Zoom to low orbit" : "Zoom out to GEO"}</button>
        <button className="tb" aria-pressed={pkOnly} onClick={() => setPkOnly(!pkOnly)} title="Satellites whose ground track crosses Pakistan in 24 hours (geometry only, not service)">Crosses Pakistan</button>
      </div>
      <div ref={el} className="plot" />
      <div className="legend" role="group" aria-label="Show or hide constellations">
        {GROUPS.map((g) => (
          <button key={g} className="chip" aria-pressed={f.groups.has(g)} onClick={() => f.toggle("groups", g)}>
            <i style={{ background: colors[g] }} />{g}{counts[g] ? <small>{counts[g].toLocaleString()}</small> : null}
          </button>
        ))}
      </div>
      <div className="overlay-status"><span className="live-dot" />{stamp && `${stamp} · `}{status} · time runs 60× faster · drag to rotate</div>
    </div>
  );
}
