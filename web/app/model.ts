import { z } from "zod";
const id = z
  .string()
  .trim()
  .min(1)
  .max(32)
  .regex(/^[\p{L}\p{N}_.-]+$/u);
const node = z.strictObject({
  id,
  x: z.number().min(-1e5).max(1e5),
  y: z.number().min(-1e5).max(1e5),
});
const bar = z.strictObject({
  id,
  i: id,
  j: id,
  E: z.number().min(1).max(1e15),
  A: z.number().min(1e-10).max(100),
  allowable: z.number().min(1).max(1e15).optional(),
});
const support = z.union([
  z.strictObject({
    node: id,
    type: z.enum(["fijo", "rodillo_x", "rodillo_y"]),
  }),
  z
    .strictObject({
      node: id,
      type: z.literal("rodillo"),
      direction: z.enum(["x", "y"]),
    })
    .transform((v) => ({
      node: v.node,
      type: `rodillo_${v.direction}` as const,
    })),
]);
const force = z.number().min(-1e12).max(1e12).default(0);
const load = z.strictObject({ node: id, fx: force, fy: force });
export const schema = z
  .strictObject({
    nodes: z.array(node).min(1).max(150),
    bars: z.array(bar).max(500),
    supports: z.array(support).max(150),
    loads: z.array(load).max(500).default([]),
  })
  .refine((m) => {
    const ids = new Set(m.nodes.map((n) => n.id));
    return (
      ids.size === m.nodes.length &&
      new Set(m.bars.map((b) => b.id)).size === m.bars.length &&
      new Set(m.supports.map((s) => s.node)).size === m.supports.length &&
      m.bars.every((b) => ids.has(b.i) && ids.has(b.j) && b.i !== b.j) &&
      [...m.loads, ...m.supports].every((s) => ids.has(s.node))
    );
  });
export type Model = z.infer<typeof schema>;
export type Result = { u: number[]; r: number[]; axial: number[] };
export type Picked = { kind: "node" | "bar"; id: string };
export type T = (es: string, en: string) => string;
export type Mode = "force" | "shape" | "ratio";
export const fmt = (n: number, d = 2) =>
  Math.abs(n) < 1e-10
    ? "0"
    : Math.abs(n) < 10 ** -d
      ? n.toExponential(2)
      : String(+n.toFixed(d));
export function parse(raw: string) {
  if (new TextEncoder().encode(raw).length > 1048576) throw Error("size");
  return schema.parse(JSON.parse(raw));
}
export const bridge: Model = schema.parse({
  nodes: [
    ["A", 0, 0],
    ["B", 3, 0],
    ["C", 6, 0],
    ["D", 9, 0],
    ["E", 12, 0],
    ["F", 1.5, 2.6],
    ["G", 4.5, 2.6],
    ["H", 7.5, 2.6],
    ["I", 10.5, 2.6],
  ].map(([id, x, y]) => ({ id, x, y })),
  bars: "AB BC CD DE FG GH HI AF FB BG GC CH HD DI IE"
    .split(" ")
    .map((id) => ({
      id,
      i: id[0],
      j: id[1],
      E: 200e9,
      A: 0.001,
      allowable: 150e6,
    })),
  supports: [
    { node: "A", type: "fijo" },
    { node: "E", type: "rodillo_y" },
  ],
  loads: ["F", "G", "H", "I"].map((node, i) => ({
    node,
    fy: i === 0 || i === 3 ? -10000 : -20000,
  })),
});
