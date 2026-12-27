import { solver } from "./solve.mjs";
let ready;
self.onmessage = async ({ data: { id, model } }) => {
  try {
    ready ??= fetch("./structura.wasm")
      .then((r) => r.arrayBuffer())
      .then(solver);
    const solve = await ready;
    self.postMessage({ id, result: solve(model) });
  } catch {
    ready = undefined;
    self.postMessage({ id, result: { error: "worker" } });
  }
};
