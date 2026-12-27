import { useEffect, useRef, useState } from "react";
import { Minus, Plus, Scan, Tags, MoveUpRight } from "lucide-react";
import { fmt, Model, Mode, Picked, Result, T } from "./model";
type Pt = { x: number; y: number };
type Props = {
  m: Model;
  s?: Result;
  t: T;
  mode: Mode;
  pick: Picked;
  select: (p: Picked) => void;
  change: (m: Model) => boolean;
};
function Vector({
  x,
  y,
  fx,
  fy,
  reaction,
  small,
}: { fx: number; fy: number; reaction: boolean; small: boolean } & Pt) {
  const norm = Math.hypot(fx, fy);
  if (norm < 1e-7) return null;
  const dx = fx / norm,
    dy = -fy / norm;
  const offset = reaction ? 33 : 13,
    len = reaction ? (small ? 22 : 38) : small ? 31 : 48;
  const color = reaction ? "var(--green)" : "var(--purple)";
  return (
    <g pointerEvents="none" transform={`translate(${x} ${y})`} fill={color}>
      <g transform={`rotate(${(Math.atan2(dy, dx) * 180) / Math.PI})`}>
        <path
          d={`M${-offset - len} 0 H${-offset - 6}`}
          stroke={color}
          strokeWidth="2.6"
          strokeLinecap="round"
        />
        <path d={`M${-offset} 0 l-12 -5 v10Z`} />
      </g>
      <text
        x={-dx * (offset + len + 8)}
        y={-dy * (offset + len + 13) + 4}
        textAnchor={dx > 0.3 ? "end" : dx < -0.3 ? "start" : "middle"}
        className="value"
      >
        {fmt(norm / 1000)} kN
      </text>
    </g>
  );
}
export default function Diagram({
  m,
  s,
  t,
  mode,
  pick,
  select,
  change,
}: Props) {
  const root = useRef<SVGSVGElement>(null);
  const [[w, h], size] = useState([800, 450]);
  const [zoom, z] = useState(1),
    [pan, move] = useState({ x: 0, y: 0 });
  const [labels, toggle] = useState(true),
    [vectors, show] = useState(true);
  const [ghost, preview] = useState<Pt>();
  const drag = useRef<{ id?: string; start: Pt; initial: Pt } | null>(null);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) =>
      size([entry.contentRect.width, entry.contentRect.height]),
    );
    observer.observe(root.current!);
    return () => observer.disconnect();
  }, []);
  const small = w < 580;
  const xs = m.nodes.map((n) => n.x),
    ys = m.nodes.map((n) => n.y);
  const left = Math.min(...xs),
    right = Math.max(...xs),
    top = Math.max(...ys),
    bottom = Math.min(...ys);
  const horizontal =
    m.loads.some((l) => l.fx !== 0) ||
    s?.r.some((v, i) => i % 2 === 0 && Math.abs(v) > 1e-7);
  const scale =
    zoom *
    Math.min(
      (w -
        (horizontal
          ? Math.min(w * 0.65, small ? 200 : 290)
          : small
            ? 86
            : 180)) /
        (right - left || 1),
      (h - (small ? 236 : 282)) / (top - bottom || 1),
    );
  const center = { x: w / 2 + pan.x, y: h / 2 - 9 + pan.y };
  const pos = (n: Pt) => ({
    x: center.x + (n.x - (left + right) / 2) * scale,
    y: center.y - (n.y - (top + bottom) / 2) * scale,
  });
  const points = new Map(m.nodes.map((n) => [n.id, pos(n)]));
  const peak = s
    ? Math.max(...m.nodes.map((_, i) => Math.hypot(s.u[2 * i], s.u[2 * i + 1])))
    : 0;
  const amp = peak ? (0.1 * Math.min(w, h)) / scale / peak : 1;
  const deformed = new Map(
    m.nodes.map((n, i) => [
      n.id,
      pos({
        x: n.x + (s?.u[2 * i] ?? 0) * amp,
        y: n.y + (s?.u[2 * i + 1] ?? 0) * amp,
      }),
    ]),
  );
  const support = new Map(m.supports.map((v) => [v.node, v.type]));
  const start = (e: React.PointerEvent, id?: string) => {
    e.stopPropagation();
    root.current?.setPointerCapture(e.pointerId);
    drag.current = {
      id,
      start: { x: e.clientX, y: e.clientY },
      initial: id ? points.get(id)! : pan,
    };
    if (id) select({ kind: "node", id });
  };
  function onMove(e: React.PointerEvent) {
    const d = drag.current;
    if (!d) return;
    const delta = { x: e.clientX - d.start.x, y: e.clientY - d.start.y };
    const point = { x: d.initial.x + delta.x, y: d.initial.y + delta.y };
    if (!d.id) move(point);
    else if (Math.hypot(delta.x, delta.y) > 4) preview(point);
  }
  function end() {
    const d = drag.current;
    if (ghost && d?.id) {
      const snap = (v: number) => Math.round(v * 10) / 10;
      change({
        ...m,
        nodes: m.nodes.map((n) =>
          n.id !== d.id
            ? n
            : {
                ...n,
                x: snap(n.x + (ghost.x - d.initial.x) / scale),
                y: snap(n.y - (ghost.y - d.initial.y) / scale),
              },
        ),
      });
    }
    drag.current = null;
    preview(undefined);
  }
  const sign = (v: number) =>
    Math.abs(v) < 1e-6 ? "var(--muted)" : v > 0 ? "var(--blue)" : "var(--red)";
  const vectorLabel = t("Cargas y reacciones", "Loads and reactions"),
    textLabel = t("Valores de barras", "Member values");
  return (
    <div className={"canvas" + (small ? " small" : "")}>
      <svg
        ref={root}
        aria-label={t(
          "Diagrama interactivo de la armadura",
          "Interactive truss diagram",
        )}
        width="100%"
        height="100%"
        onPointerDown={(e) => start(e)}
        onPointerMove={onMove}
        onPointerUp={end}
        onPointerCancel={() => {
          drag.current = null;
          preview(undefined);
        }}
      >
        {m.bars.map((b, i) => {
          const a = points.get(b.i)!,
            c = points.get(b.j)!,
            v = s?.axial[i] ?? 0;
          const ratio = b.allowable
            ? Math.abs(v) / (b.A * b.allowable)
            : undefined;
          const color =
            !s || mode === "shape"
              ? "var(--muted)"
              : mode === "force"
                ? sign(v)
                : ratio === undefined
                  ? "var(--muted)"
                  : ratio >= 1
                    ? "var(--red)"
                    : "var(--green)";
          const active = pick.kind === "bar" && pick.id === b.id;
          const line = { x1: a.x, x2: c.x, y1: a.y, y2: c.y };
          const label =
            mode === "ratio"
              ? ratio === undefined
                ? "—"
                : fmt(ratio * 100, 1) + "%"
              : fmt(v / 1000, 1);
          const selectBar = () => select({ kind: "bar", id: b.id });
          const p = deformed.get(b.i)!,
            q = deformed.get(b.j)!;
          return (
            <g
              key={b.id}
              role="button"
              aria-label={t("Barra ", "Member ") + b.id}
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") selectBar();
              }}
              onPointerDown={(e) => e.stopPropagation()}
              onClick={selectBar}
              className="member"
            >
              <line {...line} stroke="transparent" strokeWidth="19" />
              {active && (
                <line
                  {...line}
                  stroke="var(--purple)"
                  strokeOpacity=".24"
                  strokeWidth="14"
                />
              )}
              <line
                {...line}
                stroke={color}
                strokeWidth={mode === "shape" ? 2 : small ? 3.4 : 5}
                strokeDasharray={mode === "shape" ? "5 5" : undefined}
              />
              {s && mode === "shape" && (
                <line
                  x1={p.x}
                  x2={q.x}
                  y1={p.y}
                  y2={q.y}
                  stroke="var(--purple)"
                  strokeWidth="3"
                />
              )}
              {labels &&
                s &&
                mode !== "shape" &&
                Math.hypot(a.x - c.x, a.y - c.y) > (small ? 78 : 68) && (
                  <g
                    transform={`translate(${(a.x + c.x) / 2} ${(a.y + c.y) / 2})`}
                  >
                    <rect
                      x={-label.length * 3.5 - 6}
                      y="-10"
                      width={label.length * 7 + 12}
                      height="20"
                      rx="5"
                      fill="var(--panel)"
                      stroke={color}
                      strokeOpacity=".35"
                    />
                    <text
                      y="4"
                      fill={color}
                      textAnchor="middle"
                      className="value"
                    >
                      {label}
                    </text>
                  </g>
                )}
            </g>
          );
        })}
        {m.nodes.map((n, i) => {
          const { x, y } = points.get(n.id)!,
            type = support.get(n.id);
          const load = m.loads
            .filter((l) => l.node === n.id)
            .reduce((a, l) => ({ fx: a.fx + l.fx, fy: a.fy + l.fy }), {
              fx: 0,
              fy: 0,
            });
          const active = pick.kind === "node" && pick.id === n.id;
          return (
            <g key={n.id}>
              {type && (
                <g
                  transform={`translate(${x} ${y}) rotate(${type === "rodillo_x" ? 90 : 0})`}
                  stroke="var(--ink)"
                  strokeWidth="1.7"
                  fill="var(--panel)"
                >
                  <path d="M0 2 L-11 18 H11 Z" />
                  {type !== "fijo" &&
                    [-7, 0, 7].map((cx) => (
                      <circle key={cx} cx={cx} cy="21" r="2.3" />
                    ))}
                  <path
                    d={
                      type === "fijo"
                        ? "M-15 21h30m-24 0l-4 5m11-5l-4 5m11-5l-4 5m11-5l-4 5"
                        : "M-15 26h30"
                    }
                  />
                </g>
              )}
              {vectors && (
                <Vector {...load} x={x} y={y} reaction={false} small={small} />
              )}
              {vectors && s && type && (
                <Vector
                  fx={s.r[2 * i]}
                  fy={s.r[2 * i + 1]}
                  x={x}
                  y={y}
                  reaction
                  small={small}
                />
              )}
              <g
                transform={`translate(${x} ${y})`}
                className="joint"
                tabIndex={0}
                role="button"
                aria-label={t("Nodo ", "Node ") + n.id}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ")
                    select({ kind: "node", id: n.id });
                }}
                onPointerDown={(e) => start(e, n.id)}
              >
                <circle
                  r="15"
                  fill={active ? "var(--purple)" : "transparent"}
                  fillOpacity=".2"
                />
                <circle
                  r={active ? 7 : 5.5}
                  stroke={active ? "var(--purple)" : "var(--ink)"}
                  fill="var(--panel)"
                  strokeWidth="2.6"
                />
                <text
                  className="jointName"
                  textAnchor="middle"
                  x={type ? (n.x === left ? -20 : 20) : load.fy < 0 ? 15 : 0}
                  y={type ? 4 : load.fy < 0 ? -13 : 24}
                >
                  {n.id}
                </text>
              </g>
            </g>
          );
        })}
        {ghost && (
          <circle
            {...{ cx: ghost.x, cy: ghost.y }}
            r={8}
            fill="var(--purple)"
          />
        )}
      </svg>
      <div className="viewtools">
        <button
          title={vectorLabel}
          aria-label={vectorLabel}
          aria-pressed={vectors}
          onClick={() => show(!vectors)}
        >
          <MoveUpRight />
        </button>
        <button
          title={textLabel}
          aria-label={textLabel}
          aria-pressed={labels}
          onClick={() => toggle(!labels)}
        >
          <Tags />
        </button>
      </div>
      <div className="zoom">
        <button aria-label="−" onClick={() => z(Math.max(0.4, zoom / 1.25))}>
          <Minus />
        </button>
        <span>{Math.round(zoom * 100)}%</span>
        <button aria-label="+" onClick={() => z(Math.min(8, zoom * 1.25))}>
          <Plus />
        </button>
        <button
          title={t("Centrar", "Fit")}
          aria-label={t("Centrar", "Fit")}
          onClick={() => {
            z(1);
            move({ x: 0, y: 0 });
          }}
        >
          <Scan />
        </button>
      </div>
      <div className="axes">
        Y ↑<br /> └→ X
      </div>
      {mode === "shape" && s && <small className="amp">× {fmt(amp, 1)}</small>}
    </div>
  );
}
