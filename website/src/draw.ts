// Two-epoch gap slope: one line per unit from its gap at epoch 50 to its gap at epoch 500.
export interface Unit {
  id: string; setting: string; task: string; layers: number; num_3: number; seed: number;
  gap_early: number; gap_late: number; delta: number; subnet_change: number; balanced_change: number;
  display: Record<string, string>;
}

const W = 360, H = 300, L = 72, R = 288, T = 24, B = 256;

export function slope(units: Unit[], chosen: string, compare: string | null, title: string): string {
  const vals = units.flatMap((u) => [u.gap_early, u.gap_late]);
  const lo = Math.min(0, ...vals), hi = Math.max(...vals);
  const top = Math.ceil(hi / 10) * 10 || 10;
  const bottom = Math.floor(lo / 10) * 10;
  const y = (v: number) => B - ((v - bottom) / (top - bottom)) * (B - T);
  const ticks: number[] = [];
  for (let v = bottom; v <= top; v += 10) ticks.push(v);
  const grid = ticks.map((v) => `<line class="grid" x1="${L}" x2="${R}" y1="${y(v)}" y2="${y(v)}"/><text class="tick" x="${L - 8}" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join("");
  const order = [...units].sort((a, b) => Number(a.id === chosen) - Number(b.id === chosen) || Number(a.id === compare) - Number(b.id === compare));
  const lines = order.map((u) => {
    const cls = u.id === chosen ? "chosen" : u.id === compare ? "compared" : "other";
    return `<line class="unit ${cls}" x1="${L}" x2="${R}" y1="${y(u.gap_early)}" y2="${y(u.gap_late)}"/>` +
      `<circle class="dot ${cls}" cx="${L}" cy="${y(u.gap_early)}" r="3.5"/><circle class="dot ${cls}" cx="${R}" cy="${y(u.gap_late)}" r="3.5"/>`;
  }).join("");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}"><title>${title}</title>` + grid +
    `<line class="axis" x1="${L}" x2="${L}" y1="${T}" y2="${B}"/><line class="axis" x1="${R}" x2="${R}" y1="${T}" y2="${B}"/>` +
    `<text class="axis-label" x="${L}" y="${H - 16}" text-anchor="middle">epoch 50</text><text class="axis-label" x="${R}" y="${H - 16}" text-anchor="middle">epoch 500</text>` +
    `<text class="axis-label" x="${L + 4}" y="12" text-anchor="start">gap, points</text>` + lines + `</svg>`;
}
