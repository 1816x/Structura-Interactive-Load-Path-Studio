import { useState } from "react";
import {
  Plus,
  Trash2,
  CircleDot,
  Slash,
  SlidersHorizontal,
} from "lucide-react";
import { Model, Picked, T } from "./model";

function Field({
  label,
  value,
  unit,
  apply,
  min = -1e5,
  max = 1e5,
  optional = false,
}: {
  label: string;
  value?: number;
  unit: string;
  apply: (v: number) => boolean;
  min?: number;
  max?: number;
  optional?: boolean;
}) {
  const [draft, edit] = useState<string>();
  return (
    <label className="field">
      {label}
      <span>
        <input
          aria-label={label}
          type="number"
          step="any"
          required={!optional}
          min={min}
          max={max}
          value={draft ?? (value === undefined ? "" : +value.toPrecision(14))}
          placeholder="—"
          onChange={(e) => edit(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") e.currentTarget.blur();
            if (e.key === "Escape") edit(undefined);
          }}
          onBlur={(e) => {
            if (draft === undefined) return;
            if (!e.target.validity.valid) {
              e.target.reportValidity();
              edit(undefined);
              return;
            }
            apply(e.target.valueAsNumber);
            edit(undefined);
          }}
        />
        <small>{unit}</small>
      </span>
    </label>
  );
}
type Props = {
  m: Model;
  pick: Picked;
  select: (p: Picked) => void;
  change: (m: Model) => boolean;
  t: T;
};
export default function Inspector({ m, pick, select, change, t }: Props) {
  const node = m.nodes.find((n) => n.id === pick.id && pick.kind === "node");
  const bar = m.bars.find((b) => b.id === pick.id && pick.kind === "bar");
  function add(kind: Picked["kind"]) {
    const list = kind === "node" ? m.nodes : m.bars;
    let i = 1;
    const prefix = kind === "node" ? "N" : "M";
    while (list.some((v) => v.id === prefix + i)) i++;
    const id = prefix + i;
    if (kind === "node") {
      const last = m.nodes.at(-1)!;
      if (
        change({ ...m, nodes: [...m.nodes, { id, x: last.x + 2, y: last.y }] })
      )
        select({ kind, id });
    } else {
      const a = node ?? m.nodes[0];
      const other =
        m.nodes.find(
          (n) =>
            n.id !== a.id &&
            !m.bars.some(
              (b) => [b.i, b.j].includes(a.id) && [b.i, b.j].includes(n.id),
            ),
        ) ?? m.nodes.find((n) => n.id !== a.id)!;
      const b = { id, i: a.id, j: other.id, E: 2e11, A: 0.001 };
      if (change({ ...m, bars: [...m.bars, b] })) select({ kind, id });
    }
  }
  function remove() {
    if (bar) {
      if (change({ ...m, bars: m.bars.filter((b) => b !== bar) }))
        select({ kind: "node", id: bar.i });
    }
    if (node) {
      const nodes = m.nodes.filter((n) => n !== node);
      if (
        change({
          nodes,
          bars: m.bars.filter((b) => b.i !== node.id && b.j !== node.id),
          supports: m.supports.filter((s) => s.node !== node.id),
          loads: m.loads.filter((l) => l.node !== node.id),
        })
      )
        select({ kind: "node", id: nodes[0].id });
    }
  }
  const n = node ?? m.nodes[0];
  const loads = m.loads.filter((l) => l.node === n.id);
  const total = loads.reduce((a, b) => ({ fx: a.fx + b.fx, fy: a.fy + b.fy }), {
    fx: 0,
    fy: 0,
  });
  const patchBar = (values: Partial<Model["bars"][number]>) =>
    change({
      ...m,
      bars: m.bars.map((b) => (b === bar ? { ...b, ...values } : b)),
    });
  const updateForce = (key: "fx" | "fy", v: number) => {
    const load = { ...total, node: n.id, [key]: v * 1000 };
    return change({
      ...m,
      loads: [
        ...m.loads.filter((l) => l.node !== n.id),
        ...(load.fx || load.fy ? [load] : []),
      ],
    });
  };
  const support = m.supports.find((s) => s.node === n.id)?.type ?? "";
  const nodeLabel = t("Nodo", "Node"),
    barLabel = t("Barra", "Member");
  const name = bar ? barLabel : nodeLabel;
  const del = t("Eliminar", "Delete") + " " + name;
  return (
    <aside className="panel inspector">
      <h2>
        <SlidersHorizontal />
        {t("Propiedades", "Properties")}
      </h2>
      <div className="inputs">
        <div className="choose">
          {bar ? <Slash /> : <CircleDot />}
          <select
            aria-label={t("Elemento", "Element")}
            value={(bar ? "b" : "n") + (bar ?? n).id}
            onChange={(e) =>
              select({
                kind: e.target.value[0] === "b" ? "bar" : "node",
                id: e.target.value.slice(1),
              })
            }
          >
            <optgroup label={t("Nodos", "Nodes")}>
              {m.nodes.map((a) => (
                <option key={a.id} value={"n" + a.id}>
                  {nodeLabel} {a.id}
                </option>
              ))}
            </optgroup>
            <optgroup label={t("Barras", "Members")}>
              {m.bars.map((a) => (
                <option key={a.id} value={"b" + a.id}>
                  {barLabel} {a.id}
                </option>
              ))}
            </optgroup>
          </select>
          <button
            className="danger"
            title={del}
            aria-label={del}
            disabled={!bar && m.nodes.length === 1}
            onClick={remove}
          >
            <Trash2 />
          </button>
        </div>
        {bar ? (
          <>
            <h3>{t("Extremos", "Endpoints")}</h3>
            <div className="pair">
              {(["i", "j"] as const).map((k) => (
                <label key={k}>
                  {k === "i" ? t("Inicio", "Start") : t("Fin", "End")} · {k}
                  <select
                    value={bar[k]}
                    onChange={(e) => patchBar({ [k]: e.target.value })}
                  >
                    {m.nodes.map((a) => (
                      <option
                        key={a.id}
                        disabled={a.id === bar[k === "i" ? "j" : "i"]}
                      >
                        {a.id}
                      </option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
            <h3>{t("Material y sección", "Material & section")}</h3>
            <div className="pair">
              <Field
                label={t("Módulo E", "Modulus E")}
                value={bar.E / 1e9}
                unit="GPa"
                min={1e-9}
                max={1e6}
                apply={(v) => patchBar({ E: v * 1e9 })}
              />
              <Field
                label={t("Área A", "Area A")}
                value={bar.A * 1e6}
                unit="mm²"
                min={0.0001}
                max={1e8}
                apply={(v) => patchBar({ A: v / 1e6 })}
              />
            </div>
            <Field
              label={t(
                "Tensión admisible (opcional)",
                "Allowable stress (optional)",
              )}
              value={
                bar.allowable === undefined ? undefined : bar.allowable / 1e6
              }
              unit="MPa"
              min={1e-6}
              max={1e9}
              optional
              apply={(v) =>
                patchBar({ allowable: Number.isNaN(v) ? undefined : v * 1e6 })
              }
            />
          </>
        ) : (
          <>
            <h3>{t("Coordenadas", "Coordinates")}</h3>
            <div className="pair">
              {(["x", "y"] as const).map((k) => (
                <Field
                  key={k}
                  label={k.toUpperCase()}
                  value={n[k]}
                  unit="m"
                  apply={(v) =>
                    change({
                      ...m,
                      nodes: m.nodes.map((a) =>
                        a === n ? { ...n, [k]: v } : a,
                      ),
                    })
                  }
                />
              ))}
            </div>
            <h3>{t("Apoyo", "Support")}</h3>
            <select
              aria-label={t("Apoyo", "Support")}
              value={support}
              onChange={(e) => {
                const type = e.target
                  .value as Model["supports"][number]["type"];
                change({
                  ...m,
                  supports: [
                    ...m.supports.filter((a) => a.node !== n.id),
                    ...(type ? [{ node: n.id, type }] : []),
                  ],
                });
              }}
            >
              <option value="">{t("Libre", "Free")}</option>
              <option value="fijo">
                {t("Fijo · restringe X e Y", "Pin · restrains X and Y")}
              </option>
              {["x", "y"].map((k) => (
                <option key={k} value={"rodillo_" + k}>
                  {t("Rodillo · restringe ", "Roller · restrains ") +
                    k.toUpperCase()}
                </option>
              ))}
            </select>
            <h3>{t("Carga nodal", "Nodal load")}</h3>
            <div className="pair">
              {(["fx", "fy"] as const).map((k) => (
                <Field
                  key={k}
                  label={k === "fx" ? "Fx" : "Fy"}
                  min={-1e9}
                  max={1e9}
                  value={total[k] / 1000}
                  unit="kN"
                  apply={(v) => updateForce(k, v)}
                />
              ))}
            </div>
          </>
        )}
      </div>
      <div className="add">
        <button disabled={m.nodes.length >= 150} onClick={() => add("node")}>
          <Plus />
          {nodeLabel}
        </button>
        <button
          disabled={m.nodes.length < 2 || m.bars.length >= 500}
          onClick={() => add("bar")}
        >
          <Plus />
          {barLabel}
        </button>
      </div>
    </aside>
  );
}
