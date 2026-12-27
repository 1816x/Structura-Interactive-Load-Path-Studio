import { useState } from "react";
import { Table2, Lightbulb, ChevronLeft, ChevronRight } from "lucide-react";
import { fmt, Model, Picked, Result, T } from "./model";

export function Results({
  m,
  s,
  t,
  select,
}: {
  m: Model;
  s?: Result;
  t: T;
  select: (p: Picked) => void;
}) {
  const [tab, set] = useState(0);
  const labels = [
    t("Barras", "Members"),
    t("Desplazamientos", "Displacements"),
    t("Reacciones", "Reactions"),
  ];
  const headings = [
    [
      t("Barra", "Member"),
      "L (m)",
      t("Axil (kN)", "Axial (kN)"),
      "σ (MPa)",
      t("Utilización", "Utilization"),
    ],
    [t("Nodo", "Node"), "Ux (mm)", "Uy (mm)", "|U| (mm)"],
    [t("Apoyo", "Support"), "Rx (kN)", "Ry (kN)"],
  ];
  return (
    <section className="panel results">
      <div className="row">
        <h2>
          <Table2 />
          {t("Resultados", "Results")}
        </h2>
        <div className="tabs">
          {labels.map((l, i) => (
            <button key={i} aria-pressed={tab === i} onClick={() => set(i)}>
              {l}
            </button>
          ))}
        </div>
      </div>
      {!s ? (
        <p>{t("Sin resultados", "No results")}</p>
      ) : (
        <div className="scroll" tabIndex={0}>
          <table>
            <thead>
              <tr>
                {headings[tab].map((l) => (
                  <th key={l}>{l}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {tab === 0
                ? m.bars.map((b, i) => {
                    const a = m.nodes.find((n) => n.id === b.i)!,
                      c = m.nodes.find((n) => n.id === b.j)!;
                    const v = s.axial[i],
                      ratio = b.allowable
                        ? Math.abs(v) / (b.allowable * b.A)
                        : undefined;
                    return (
                      <tr key={b.id}>
                        <td>
                          <button
                            onClick={() => select({ kind: "bar", id: b.id })}
                          >
                            {b.id}
                          </button>
                        </td>
                        <td>{fmt(Math.hypot(c.x - a.x, c.y - a.y))}</td>
                        <td
                          className={v > 1e-6 ? "blue" : v < -1e-6 ? "red" : ""}
                        >
                          {fmt(v / 1000)}
                        </td>
                        <td>{fmt(v / b.A / 1e6)}</td>
                        <td
                          className={
                            ratio !== undefined && ratio >= 1 ? "red" : ""
                          }
                        >
                          {ratio === undefined
                            ? "—"
                            : fmt(ratio * 100, 1) + "%"}
                        </td>
                      </tr>
                    );
                  })
                : m.nodes.map((n, i) => {
                    if (tab === 2 && !m.supports.some((a) => a.node === n.id))
                      return null;
                    const [x, y] = (tab === 1 ? s.u : s.r)
                      .slice(2 * i, 2 * i + 2)
                      .map((v) => (tab === 1 ? v * 1000 : v / 1000));
                    return (
                      <tr key={n.id}>
                        <td>
                          <button
                            onClick={() => select({ kind: "node", id: n.id })}
                          >
                            {n.id}
                          </button>
                        </td>
                        <td>{fmt(x, 4)}</td>
                        <td>{fmt(y, 4)}</td>
                        {tab === 1 && <td>{fmt(Math.hypot(x, y), 4)}</td>}
                      </tr>
                    );
                  })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
export function Lesson({ t }: { t: T }) {
  const [i, set] = useState(0);
  const lessons = [
    [
      t("¿Por dónde viaja la carga?", "Where does the load go?"),
      t(
        "En el puente Warren, el cordón superior se comprime y el inferior se estira. Duplica la carga en G y compara las reacciones en A y E. ¿Qué apoyo recibe más carga?",
        "In the Warren bridge, the upper chord shortens and the lower chord stretches. Double the load at G and compare reactions at A and E. Which support takes more load?",
      ),
    ],
    [
      t("Rigidez y deformación", "Stiffness and deformation"),
      t(
        "En la triangular, duplica el área de AC. Su rigidez EA/L se duplica. Compara el axil y el desplazamiento de C. En una armadura isostática, el equilibrio fija los axiles.",
        "In the triangle, double the area of AC. Its stiffness EA/L doubles. Compare axial force and motion at C. In a determinate truss, equilibrium fixes the forces.",
      ),
    ],
    [
      t("¿Qué impide el movimiento?", "What prevents motion?"),
      t(
        "Quita el apoyo en B de la triangular. Puede girar alrededor de A. Deshaz el cambio y compara con la deformada amplificada.",
        "Remove the support at B in the triangle. It can rotate about A. Undo and compare with the amplified deformed shape.",
      ),
    ],
    [
      t("Leer la utilización", "Reading utilization"),
      t(
        "Introduce una tensión admisible en una barra. El cociente |N|/(A·σadm) alcanza el 100 % al llegar a ese valor. Este modelo no comprueba el pandeo.",
        "Enter an allowable stress for a member. The ratio |N|/(A·σallow) reaches 100% at that stress. This model does not check buckling.",
      ),
    ],
  ];
  return (
    <article className="panel lesson">
      <div className="row">
        <h2>
          <Lightbulb />
          {t("Lección", "Lesson")} {i + 1}/{lessons.length}
        </h2>
        <div>
          <button
            aria-label={t("Anterior", "Previous")}
            onClick={() => set((i + 3) % 4)}
          >
            <ChevronLeft />
          </button>
          <button
            aria-label={t("Siguiente", "Next")}
            onClick={() => set((i + 1) % 4)}
          >
            <ChevronRight />
          </button>
        </div>
      </div>
      <h4>{lessons[i][0]}</h4>
      <p>{lessons[i][1]}</p>
    </article>
  );
}
