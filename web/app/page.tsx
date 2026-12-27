"use client";
import { useEffect, useState, useRef } from "react";
import {
  Download,
  Upload,
  Sun,
  Moon,
  Undo2,
  Check,
  ChevronDown,
  Plus,
  AlertTriangle,
  Activity,
  ChartNoAxesColumn,
  Percent,
  CloudOff,
  HardDrive,
  Globe2,
  X,
} from "lucide-react";
import triangular from "../../ejemplos/triangular.json";
import pratt from "../../ejemplos/pratt.json";
import redundant from "../../ejemplos/hiperestatica.json";
import { bridge, Mode, Model, T, Picked, schema, parse } from "./model";
import { useStudio } from "./useStudio";
import Diagram from "./Diagram";
import Inspector from "./Inspector";
import { Results, Lesson } from "./Results";

const examples = [
  bridge,
  triangular,
  pratt,
  redundant,
  { nodes: [{ id: "A", x: 0, y: 0 }], bars: [], loads: [], supports: [] },
].map((a) => schema.parse(a));
function title(m: Model) {
  return examples.findIndex((e) => JSON.stringify(m) === JSON.stringify(e));
}
export default function Home() {
  const { m, change, undo, canUndo, issue, notify, saved, error, solution } =
    useStudio();
  const [english, en] = useState(false),
    [dark, theme] = useState(false);
  const [mode, setMode] = useState<Mode>("force");
  const [pick, select] = useState<Picked>({ kind: "node", id: "G" });
  const [generation, reset] = useState(0);
  const file = useRef<HTMLInputElement>(null);
  const t: T = (a, b) => (english ? b : a);
  useEffect(() => {
    document.documentElement.lang = english ? "en" : "es";
  }, [english]);
  const name = title(m);
  const presets = [
    t("Puente Warren", "Warren bridge"),
    t("Triangular", "Triangle"),
    t("Armadura Pratt", "Pratt truss"),
    t("Hiperestática", "Indeterminate"),
    t("Modelo nuevo", "New model"),
  ];
  function load(next: Model) {
    if (change(next)) {
      select({ kind: "node", id: next === examples[0] ? "G" : next.nodes[0].id });
      reset((g) => g + 1);
    }
  }
  async function open(f: File) {
    try {
      if (f.size > 1048576) throw Error();
      load(parse(await f.text()));
    } catch {
      notify("import");
    }
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(m, null, 2)], { type: "application/json" }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = "structura.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const messages: Record<string, string> = {
    links: t(
      "Armadura inestable. Faltan barras o apoyos para restringir el movimiento.",
      "Unstable truss. Add members or supports to restrain motion.",
    ),
    mechanism: t(
      "Mecanismo o matriz singular. Revisa apoyos, alineación y diagonales.",
      "Mechanism or singular matrix. Check supports, alignment and bracing.",
    ),
    length: t(
      "Barra de longitud nula. Separa sus extremos.",
      "Zero-length member. Move the endpoints apart.",
    ),
    worker: t(
      "No se pudo iniciar WASM. Recarga la página.",
      "WASM could not start. Reload the page.",
    ),
    precision: t(
      "Error numérico. Revisa unidades y rigideces.",
      "Numerical error. Check units and stiffnesses.",
    ),
    size: t("El modelo supera los límites.", "Model exceeds limits."),
    invalid: t(
      "Datos fuera de rango. Revisa las propiedades.",
      "Invalid input. Check the property limits.",
    ),
    conflict: t(
      "Otra pestaña cambió el modelo. Exporta tus cambios y recarga antes de seguir.",
      "Another tab changed the model. Export your edits and reload before continuing.",
    ),
    storage: t(
      "No se pudo recuperar el modelo local. Editar reemplazará la copia si hay espacio.",
      "Could not restore the local model. Editing will replace it if space allows.",
    ),
    import: t(
      "Archivo rechazado. Usa JSON de armaduras 2D de hasta 1 MiB con identificadores de texto. Los marcos se resuelven con Python.",
      "File rejected. Use 2D truss JSON up to 1 MiB with string IDs. Use Python for frames.",
    ),
  };
  const modes = [
    ["force", ChartNoAxesColumn, t("Axiales", "Axial forces")],
    ["shape", Activity, t("Deformada", "Deformed")],
    ["ratio", Percent, t("Utilización", "Utilization")],
  ] as const;
  const legend =
    mode === "force"
      ? [
          ["blue", t("Tracción", "Tension") + " (+)"],
          ["red", t("Compresión", "Compression") + " (−)"],
        ]
      : mode === "shape"
        ? [
            ["muted", t("Original", "Original")],
            ["purple", t("Deformada", "Deformed")],
          ]
        : [
            ["green", "< 100%"],
            ["red", "≥ 100%"],
            ["muted", t("Sin límite definido", "No limit set")],
          ];
  const status = error
    ? t("Sin solución", "Unsolved")
    : solution
      ? t("Resuelto", "Solved")
      : t("Calculando…", "Solving…");
  const selected = (pick.kind === "bar" ? m.bars : m.nodes).some(
    (x) => x.id === pick.id,
  )
    ? pick
    : { kind: "node" as const, id: m.nodes[0].id };
  return (
    <main className={dark ? "dark" : ""}>
      <header>
        <div className="wrap row">
          <div className="brand">
            <svg viewBox="0 0 36 36" width="36" aria-hidden="true">
              <rect width="36" height="36" rx="10" fill="#6745ed" />
              <path
                d="M6 25L13 11L22 25L29 11M6 25H30L23 11H13"
                fill="none"
                stroke="white"
                strokeWidth="2.1"
                strokeLinejoin="round"
              />
            </svg>
            Structura<span>Load Path Studio</span>
          </div>
          <nav>
            <button
              aria-label={t("English", "Español")}
              onClick={() => en(!english)}
            >
              <Globe2 />
              {english ? "ES" : "EN"}
            </button>
            <button
              aria-label={t("Cambiar tema", "Change theme")}
              onClick={() => theme(!dark)}
            >
              {dark ? <Sun /> : <Moon />}
            </button>
            <i />
            <input
              ref={file}
              type="file"
              hidden
              accept=".json,application/json"
              onChange={(e) => {
                const f = e.target.files?.[0];
                e.target.value = "";
                if (f) void open(f);
              }}
            />
            <button
              className="border"
              aria-label={t("Importar", "Import")}
              onClick={() => file.current?.click()}
            >
              <Upload />
              <span>{t("Importar", "Import")}</span>
            </button>
            <button
              className="primary"
              aria-label={t("Exportar", "Export")}
              onClick={download}
            >
              <Download />
              <span>{t("Exportar", "Export")}</span>
            </button>
          </nav>
        </div>
      </header>
      <div className="wrap">
        <section className="project row">
          <div>
            <div className="title">
              <h1>
                {presets[name] ?? t("Modelo personalizado", "Custom model")}
              </h1>
              <ChevronDown />
              <select
                aria-label={t("Ejemplos", "Examples")}
                value=""
                onChange={(e) => load(examples[+e.target.value])}
              >
                <option value="" disabled>
                  {t("Abrir ejemplo", "Load example")}
                </option>
                {presets.map((a, i) => (
                  <option key={i} value={i}>
                    {a}
                  </option>
                ))}
              </select>
            </div>
            <div className="meta">
              {m.nodes.length} {t("nodos", "nodes")} <b>·</b> {m.bars.length}{" "}
              {t("barras", "members")} <b>·</b> {m.supports.length}{" "}
              {t("apoyos", "supports")} <b>·</b> m / kN
            </div>
          </div>
          <div className="actions">
            <small>
              {saved ? <HardDrive /> : <CloudOff />}
              {saved
                ? t("Guardado local", "Saved locally")
                : t("Sin guardar", "Unsaved")}
            </small>
            <button
              className="border"
              aria-label={t("Deshacer", "Undo")}
              disabled={!canUndo}
              onClick={undo}
            >
              <Undo2 />
            </button>
            <button className="border" onClick={() => load(examples[4])}>
              <Plus />
              {t("Nuevo", "New")}
            </button>
          </div>
        </section>
        {issue && (
          <div className="notice" role="alert">
            {messages[issue]}
            <button
              aria-label={t("Cerrar", "Dismiss")}
              onClick={() => notify("")}
            >
              <X />
            </button>
          </div>
        )}
        <div className="workspace">
          <section className="panel diagram">
            <div className="row modebar">
              <div className="modes">
                {modes.map(([id, Icon, label]) => (
                  <button
                    key={id}
                    aria-pressed={mode === id}
                    onClick={() => setMode(id)}
                  >
                    <Icon />
                    {label}
                  </button>
                ))}
              </div>
              <span role="status" className={"badge " + (error ? "bad" : "")}>
                {error ? <AlertTriangle /> : solution ? <Check /> : null}
                {status}
              </span>
            </div>
            {error && (
              <div role="alert" className="notice">
                {messages[error]}
              </div>
            )}
            <Diagram
              key={generation}
              m={m}
              s={solution}
              t={t}
              mode={mode}
              pick={selected}
              select={select}
              change={change}
            />
            <div className="legend">
              {[
                ...legend,
                ["purple", t("Carga", "Load")],
                ["green", t("Reacción", "Reaction")],
              ].map(([color, l], i) => (
                <span key={i}>
                  <i className={color}>
                    {i >= legend.length
                      ? i === legend.length
                        ? "↓"
                        : "↑"
                      : "━"}
                  </i>
                  {l}
                </span>
              ))}
              <small>
                {mode === "force"
                  ? "kN"
                  : mode === "shape"
                    ? "× " + t("escala", "scale")
                    : "|N| / (A · σ)"}
              </small>
            </div>
          </section>
          <Inspector
            key={selected.kind + selected.id}
            m={m}
            t={t}
            pick={selected}
            select={select}
            change={change}
          />
          <Results m={m} s={solution} t={t} select={select} />
          <Lesson t={t} />
        </div>
        <footer>
          {t(
            "Simulación educativa de armaduras 2D. No apta para cálculo profesional.",
            "Educational 2D truss simulation. Not for professional design.",
          )}
        </footer>
      </div>
    </main>
  );
}
