import path from "node:path";
export default {
  ...(process.env.STRUCTURA_STATIC === "1" ? { output: "export" } : {}),
  turbopack: { root: path.resolve("..") },
  devIndicators: false,
  poweredByHeader: false,
};
