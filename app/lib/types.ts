export type Design = { category: string; what: string; why: string; how: string };
export type Visual = { id: string; title: string; subtitle: string; source: string; size?: "xs" | "sm" | "md" | "lg"; design?: Design };
export type Stat = { value: string; label: string; def?: string; tone?: "pakistan" };
export type Detail = { title: string; body?: string[]; figure?: Visual };
export type Note = { kind: "caution" | "info"; text: string };
export type Section = {
  id: string; title: string; lede?: string; layout: "wide" | "split" | "stack"; visuals: Visual[]; finding?: string;
  note?: Note; details?: Detail[]; extra?: Visual[]; table?: string;
};
export type Chapter = {
  id: string; n: number; tab: string; title: string; question: string; filters?: boolean; stats: Stat[]; sections: Section[];
  takeaway: string; next: { id: string; label: string }; pages: DashPageT[];
};
export type Overview = {
  kicker: string; question: string; lede: string; stats: Stat[];
  chapters: { id: string; n: number; title: string; line: string }[]; link: string;
};
export type Conclusion = {
  id: string; tab: string; title: string; visual: Visual; findings: { n: number; title: string; value: string; text: string }[];
  limits: string[]; message: string;
};
export type Technique = { name: string; variables: string; why: string; result: string; figure?: Visual };
export type Methods = {
  id: string; tab: string; title: string; question: string;
  stages: { n: number; title: string; summary: string; details?: string[]; techniques?: boolean }[];
  techniques: Technique[];
  consistency: { topic: string; numbers: string; status: string; text: string }[];
  audit: { q: string; status: string; where: string; note: string }[];
  sources: { name: string; use: string }[];
  lectures: { lecture: string; use: string }[];
};
export type Story = {
  title: string; team: string; course: string; as_of: string;
  overview: Overview; chapters: Chapter[]; conclusion: Conclusion; methods: Methods;
};
export type Fleet = {
  as_of: string; groups: string[]; name: string[]; id: string[]; norad: number[]; epoch: string[];
  n: number[]; e: number[]; i: number[]; raan: number[]; argp: number[]; m: number[];
  bstar: number[]; ndot: number[]; nddot: number[]; rev: number[]; elset: number[];
  g: number[]; c: string[]; reg: string[]; alt: number[]; pk: number[]; vis: number[]; ly: number[];
};
export type PkSat = {
  name: string; display: string; norad: number; intl: string; year: number; perigee: number; apogee: number; incl: number;
  period: number; regime: string; track: boolean; visible: boolean; max_el: number; role: string; mission: string; built_by: string;
};
export type QualityCheck = { area: string; check: string; status: "pass" | "fixed" | "warn"; found: string; action: string };
export type Quality = { as_of: string; summary: Record<string, number>; checks: QualityCheck[]; rules: string[] };
export type CardT = {
  kind: "chart" | "text"; area: string; visual?: Visual; finding?: string | null; note?: Note | null;
  details: (Detail & { table?: string })[]; title?: string; body?: string[]; tone?: "info" | "caution";
};
export type DashPageT = {
  id: string; tab: string; title: string; stats: Stat[]; grid: string[]; rows: string; cards: CardT[];
  takeaway: string; next: { id: string; label: string };
};
