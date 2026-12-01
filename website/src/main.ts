import "@fontsource/schibsted-grotesk/latin-400.css";
import "@fontsource/schibsted-grotesk/latin-500.css";
import "@fontsource/dm-mono/latin-400.css";
import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { slope, type Unit } from "./draw";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREF_KEY = "study-018-bench";
const LEAD = "mult-16-10000-s1";

interface Setting { key: string; label: string; n: number; display: { mean_delta: string; n: string } }
interface Bench { setting: string; unit: string; compare: string }
let state: Bench = { setting: "mult-16", unit: LEAD, compare: "" };
let data: StudyData;
let units: Unit[] = [];
let settings: Setting[] = [];
let walk: Playback | undefined;

const byId = (id: string) => units.find((u) => u.id === id);
const ofSetting = (k: string) => units.filter((u) => u.setting === k);
const settingOf = (k: string) => settings.find((s) => s.key === k)!;
const claim = (id: string) => data.claims.find((c) => c.id === id)!.text;
const name = (u: Unit) => `${settingOf(u.setting).label}, ${u.display.num_3} backdoor samples, seed ${u.display.seed}`;

function factRows(u: Unit): [string, string][] {
  const d = u.display;
  return [
    ["Gap at epoch 50, BalancedSubnet minus Subnet accuracy", `${d.gap_early} points`],
    ["Gap at epoch 500, same two methods", `${d.gap_late} points`],
    ["Delta, epoch 500 gap minus epoch 50 gap", `${d.delta} points`],
    ["Subnet accuracy change, epoch 50 to 500", `${d.subnet_change} points`],
    ["BalancedSubnet accuracy change, epoch 50 to 500", `${d.balanced_change} points`],
  ];
}

function fillFacts(dl: HTMLElement, u: Unit): void {
  dl.replaceChildren(...factRows(u).flatMap(([k, v]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v; dd.className = "mono";
    return [dt, dd];
  }));
}

function renderSettings(): void {
  document.querySelectorAll<HTMLButtonElement>("#settings button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.setting === state.setting)));
}

function renderUnits(): void {
  const list = document.querySelector<HTMLElement>("#units")!;
  list.replaceChildren(...ofSetting(state.setting).map((u) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.unit = u.id;
    b.setAttribute("aria-pressed", String(u.id === state.unit));
    b.innerHTML = `<span class="mono">${u.display.num_3} samples, seed ${u.display.seed}</span><span class="mono delta">Delta ${u.display.delta}</span>`;
    b.addEventListener("click", () => { walk?.pause(); select(u.id); });
    li.append(b);
    return li;
  }));
}

function renderSheet(): void {
  const u = byId(state.unit)!;
  document.querySelector("#unit-title")!.textContent = name(u);
  fillFacts(document.querySelector<HTMLElement>("#unit-facts")!, u);
  const sel = document.querySelector<HTMLSelectElement>("#compare")!;
  const others = units.filter((o) => o.id !== u.id);
  if (!byId(state.compare) || state.compare === u.id) state.compare = (others.find((o) => o.setting === u.setting) ?? others[0]).id;
  sel.replaceChildren(...others.map((o) => new Option(name(o), o.id, false, o.id === state.compare)));
  const o = byId(state.compare)!;
  const a = factRows(u), b = factRows(o);
  const block = (x: Unit, rows: [string, string][]) => `<div class="cmp"><h4>${name(x)}</h4><dl class="pair-list">` +
    rows.map(([k, v]) => `<dt>${k}</dt><dd class="mono">${v}</dd>`).join("") + "</dl></div>";
  document.querySelector<HTMLElement>("#compare-table")!.innerHTML = block(u, a) + block(o, b);
  const s = settingOf(u.setting);
  const cap = `${s.label}: ${s.display.n} units, mean Delta ${s.display.mean_delta} points. Chosen unit in colour, compared unit dashed.`;
  document.querySelector("#chart-cap")!.textContent = cap;
  document.querySelector("#chart")!.innerHTML = slope(ofSetting(u.setting), u.id, o.setting === u.setting ? o.id : null, cap);
}

function select(id: string): void {
  const u = byId(id)!;
  state = { ...state, setting: u.setting, unit: id };
  writePrefs(PREF_KEY, state);
  renderSettings();
  renderUnits();
  renderSheet();
}

function text(id: string, claimId: string): void {
  document.querySelector(`#${id}`)!.textContent = claim(claimId);
}

function render(d: StudyData): void {
  data = d;
  units = d.units as Unit[];
  settings = d.settings as Setting[];
  const saved = readPrefs<Bench>(PREF_KEY, state);
  if (typeof saved.unit === "string" && byId(saved.unit)) state = { setting: byId(saved.unit)!.setting, unit: saved.unit, compare: typeof saved.compare === "string" ? saved.compare : "" };
  text("finding", "C1"); text("control", "C2"); text("caveat", "C5"); text("c8", "C8"); text("c6", "C6");
  text("c1", "C1"); text("c9", "C9"); text("c2", "C2"); text("c5", "C5"); text("c7", "C7"); text("c3", "C3"); text("c4", "C4");
  const lead = byId(LEAD)!;
  const leadCap = `Saved example: ${name(lead)}. Delta ${lead.display.delta} points.`;
  document.querySelector("#lead-cap")!.textContent = leadCap;
  document.querySelector("#lead-slope")!.innerHTML = slope([lead], lead.id, null, leadCap);
  fillFacts(document.querySelector<HTMLElement>("#lead-facts")!, lead);
  document.querySelector<HTMLElement>("#claim-list")!.replaceChildren(...d.claims.map((c) => {
    const li = document.createElement("li");
    li.innerHTML = `<span class="mono">${c.id}</span> `;
    li.append(c.text);
    return li;
  }));
  document.querySelector<HTMLElement>("#settings")!.replaceChildren(...settings.map((s) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.setting = s.key;
    b.innerHTML = `<span>${s.label}</span><span class="mono muted">mean Delta ${s.display.mean_delta}</span>`;
    b.addEventListener("click", () => { walk?.pause(); select(ofSetting(s.key)[0].id); });
    return b;
  }));
  select(state.unit);
}

function wire(): void {
  document.querySelector<HTMLSelectElement>("#compare")!.addEventListener("change", (e) => {
    state.compare = (e.target as HTMLSelectElement).value;
    writePrefs(PREF_KEY, state);
    renderSheet();
  });
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const hideWalk = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; playstate.hidden = reducedMotion.matches; };
  hideWalk();
  reducedMotion.addEventListener("change", hideWalk);
  walk = new Playback(9, 900, (i) => { const list = ofSetting(state.setting); const u = list[Math.min(i, list.length - 1)]; select(u.id); }, (s) => {
    playstate.textContent = s;
    pause.disabled = s !== "playing";
  });
  play.addEventListener("click", () => { walk!.reset(); walk!.play(); });
  pause.addEventListener("click", () => walk!.pause());
  document.querySelector("#export")!.addEventListener("click", () => {
    const u = byId(state.unit)!, o = byId(state.compare)!;
    const strip = (x: Unit) => ({ id: x.id, ...x.display });
    downloadJson(`case-note-${u.id}.json`, { kind: "case-note", cohort: data.cohort, cohort_sha256: data.cohort_sha256, unit: strip(u), compare: strip(o) }, data, ["C1", "C9", "C10"]);
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

wire();
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
