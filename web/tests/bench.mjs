import { readFile } from "node:fs/promises";
import os from "node:os";
import { solver } from "../public/solve.mjs";
function grid(side, braces) {
  const nodes = [],
    bars = [],
    loads = [];
  const id = (x, y) => String(y * side + x);
  function connect(i, j) {
    bars.push({ id: i + "-" + j, i, j, E: 2e11, A: 1e-3 });
  }
  for (let y = 0; y < side; y++)
    for (let x = 0; x < side; x++) {
      const i = id(x, y);
      nodes.push({ id: i, x, y });
      if (x) connect(id(x - 1, y), i);
      if (y) connect(id(x, y - 1), i);
      if (x && y && (x === 1 || y === 1 || braces > 2 * side - 3)) {
        connect(id(x - 1, y - 1), i);
        if (x > 1 && y > 1) braces--;
      }
      if (y === side - 1) loads.push({ node: i, fx: 100, fy: -1000 });
    }
  return {
    nodes,
    bars,
    loads,
    supports: [
      { node: "0", type: "fijo" },
      { node: String(side - 1), type: "rodillo_y" },
    ],
  };
}
const models = [grid(4, 9), grid(7, 36), grid(10, 70)];
const solve = await solver(
  await readFile(new URL("../public/structura.wasm", import.meta.url)),
);
if (process.argv[2] === "fixtures") {
  for (const file of process.argv.slice(3))
    models.push(JSON.parse(await readFile(file, "utf8")));
  console.log(JSON.stringify(models.map((m) => [m, solve(m)])));
} else {
  console.log(
    process.version,
    os.platform(),
    os.arch(),
    os.cpus()[0].model,
    os.availableParallelism(),
  );
  for (const m of models) {
    function sample() {
      const start = performance.now();
      const result = solve(m);
      if (result.error) throw Error(result.error);
      return performance.now() - start;
    }
    for (let i = 0; i < 30; i++) sample();
    const ms = Array.from({ length: 200 }, sample).sort((a, b) => a - b);
    console.log(
      m.nodes.length,
      m.bars.length,
      "p50/p95 ms",
      ms[99].toFixed(3),
      ms[189].toFixed(3),
    );
  }
}
