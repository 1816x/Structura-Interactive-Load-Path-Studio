import { test, expect, Page } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { parse } from "../app/model";
const button = (p: Page, name: string) =>
  p.getByRole("button", { name, exact: true });
async function edit(p: Page, name: string, value: string) {
  const input = p.getByRole("spinbutton", { name, exact: true });
  await input.fill(value);
  await input.press("Enter");
}
test.beforeEach(async ({ page }) => {
  const worker = page.waitForEvent("worker");
  const wasm = page.waitForResponse((r) => r.url().endsWith("/structura.wasm"));
  await page.goto("/");
  expect((await worker).url()).toContain("/worker.mjs");
  const response = await wasm;
  expect(response.ok()).toBeTruthy();
  expect(response.headers()["content-type"]).toContain("application/wasm");
  expect((await response.body()).subarray(0, 4).toString("hex")).toBe(
    "0061736d",
  );
  await expect(page.getByRole("status")).toHaveText("Resuelto");
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});
test("carga, geometría, guardado y resultados", async ({ page: p }) => {
  await expect(p.getByText("30 kN", { exact: true })).toHaveCount(2);
  await edit(p, "Fy", "-40");
  await button(p, "Reacciones").click();
  await expect(p.getByRole("table")).toContainText("42.5");
  await expect(p.getByRole("table")).toContainText("37.5");
  await p.reload();
  await expect(p.getByLabel("Fy", { exact: true })).toHaveValue("-40");
  await button(p, "Nodo B").click();
  await edit(p, "X", "2.8");
  await button(p, "Deshacer").click();
  await expect(p.getByLabel("X", { exact: true })).toHaveValue("3");
  await button(p, "Deformada").click();
  await expect(p.locator(".amp")).toBeVisible();
  await button(p, "Utilización").click();
  await button(p, "English").click();
  await button(p, "Change theme").click();
  await expect(p.getByRole("status")).toHaveText("Solved");
  await button(p, "Displacements").click();
  await expect(p.getByRole("table")).toContainText("Uy (mm)");
});
test("crea una barra de dos metros y verifica PL/EA", async ({ page: p }) => {
  await button(p, "Nuevo").click();
  await expect(p.getByRole("main").getByRole("alert")).toContainText(
    "inestable",
  );
  await p.getByLabel("Apoyo", { exact: true }).selectOption("fijo");
  await button(p, "Nodo").click();
  await p.getByLabel("Apoyo", { exact: true }).selectOption("rodillo_y");
  await edit(p, "Fx", "10");
  await button(p, "Barra").click();
  await expect(p.getByRole("table")).toContainText("10");
  await edit(p, "Módulo E", "100");
  await edit(p, "Área A", "500");
  await edit(p, "Tensión admisible (opcional)", "80");
  await expect(p.getByRole("table")).toContainText("25%");
  await button(p, "Desplazamientos").click();
  await expect(p.getByRole("table")).toContainText("0.4");
  await button(p, "Eliminar Barra").click();
  await expect(p.getByRole("table")).toHaveCount(0);
  await expect(p.getByRole("status")).toHaveText("Sin solución");
});
test("importación, exportación y rechazo de marcos y mecanismos", async ({
  page: p,
}) => {
  const input = p.locator("input[type=file]");
  const upload = async (name: string) => {
    const chooser = p.waitForEvent("filechooser");
    await button(p, "Importar").click();
    await (await chooser).setFiles("../ejemplos/" + name + ".json");
  };
  await upload("triangular");
  await expect(p.getByRole("table")).toContainText("-6.01");
  const downloading = p.waitForEvent("download");
  await button(p, "Exportar").click();
  const path = await (await downloading).path();
  expect(parse(await readFile(path, "utf8"))).toEqual(
    parse(await readFile("../ejemplos/triangular.json", "utf8")),
  );
  await upload("viga-simple");
  await expect(p.getByRole("main").getByRole("alert")).toContainText(
    "rechazado",
  );
  await expect(p.getByRole("table")).toContainText("-6.01");
  await input.setInputFiles({
    name: "test.json",
    mimeType: "application/json",
    buffer: Buffer.from('{"nodes":[]}'),
  });
  await expect(p.getByRole("table")).toContainText("-6.01");
  await upload("inestable-colineal");
  await expect(p.getByRole("main").getByRole("alert")).toContainText(
    "singular",
  );
  await expect(p.getByRole("table")).toHaveCount(0);
  await input.setInputFiles(path);
  await expect(p.getByRole("table")).toContainText("-6.01");
});

test("preserva un borrador ilegible y detecta una edición concurrente", async ({
  page: p,
}) => {
  const key = "structura:truss:1";
  await p.evaluate((k) => localStorage.setItem(k, "{"), key);
  await p.reload();
  await expect(p.getByText(/No se pudo recuperar/)).toBeVisible();
  expect(await p.evaluate((k) => localStorage.getItem(k), key)).toBe("{");
  await edit(p, "Fy", "-45");
  await expect(p.getByRole("status")).toHaveText("Resuelto");
  const other = await p.context().newPage();
  await other.goto("/");
  await expect(other.getByLabel("Fy", { exact: true })).toHaveValue("-45");
  await edit(other, "Fy", "-30");
  await expect(other.getByRole("status")).toHaveText("Resuelto");
  await edit(p, "Fy", "-50");
  await expect(p.getByText(/Otra pestaña/)).toBeVisible();
  await p.reload();
  await expect(p.getByLabel("Fy", { exact: true })).toHaveValue("-30");
});

test("arrastra una articulación y vuelve al ejemplo", async ({ page: p }) => {
  const target = button(p, "Nodo G").locator("circle").last();
  const box = (await target.boundingBox())!;
  const x = box.x + box.width / 2,
    y = box.y + box.height / 2;
  await p.mouse.move(x, y);
  await p.mouse.down();
  await p.mouse.move(x + 14, y + 10, { steps: 6 });
  await p.mouse.up();
  await expect(p.getByLabel("X", { exact: true })).not.toHaveValue("4.5");
  await expect(p.getByRole("status")).toHaveText("Resuelto");
  await p.getByLabel("Ejemplos").selectOption("0");
  await expect(p.getByLabel("X", { exact: true })).toHaveValue("4.5");
  await p.route("**/structura.wasm", (r) => r.abort());
  await p.reload();
  await expect(p.getByText(/No se pudo iniciar WASM/)).toBeVisible();
  await expect(p.getByRole("table")).toHaveCount(0);
});

test("Warren · G = −40 kN y resultados en inglés", async ({
  page: p,
}, info) => {
  const row = (id: string) => p.getByRole("row").filter({ has: button(p, id) });
  const capture = async (name: string) => {
    if (!process.env.STUDIO_SHOTS) return;
    await p.mouse.move(0, 0);
    await p.evaluate(async () => {
      await document.fonts.ready;
      window.scrollTo(0, 0);
    });
    await p.screenshot({
      path: `${process.env.STUDIO_SHOTS}/${info.project.name}-${name}.png`,
      animations: "disabled",
      caret: "hide",
      fullPage: true,
    });
  };
  await button(p, "English").click();
  await button(p, "Node G").click();
  await expect(p.getByLabel("Fy", { exact: true })).toHaveValue("-20");
  await edit(p, "Fy", "-40");
  await button(p, "Axial forces").click();
  await expect(row("BC").getByRole("cell").nth(2)).toHaveText("62.02");
  await expect(row("GH").getByRole("cell").nth(2)).toHaveText("-57.69");
  await expect(button(p, "Member GH").locator("line").last()).toHaveAttribute(
    "stroke",
    "var(--red)",
  );
  await expect(button(p, "Member BC").locator("line").last()).toHaveAttribute(
    "stroke",
    "var(--blue)",
  );
  await capture("axial");
  await button(p, "Reactions").click();
  await expect(row("A").getByRole("cell").nth(2)).toHaveText("42.5");
  await expect(row("E").getByRole("cell").nth(2)).toHaveText("37.5");
  await capture("reactions");
  await button(p, "Deformed").click();
  await button(p, "Displacements").click();
  await expect(row("C").getByRole("cell").nth(2)).toHaveText("-5.3953");
  await expect(p.locator(".amp")).toHaveText(/^× [0-9]/);
  await expect(p.locator(".member line[stroke-dasharray]")).toHaveCount(15);
  await capture("deformed");
  await button(p, "Members").click();
  await button(p, "Utilization").click();
  await expect(row("BC").getByRole("cell").last()).toHaveText("41.3%");
  await expect(row("GH").getByRole("cell").last()).toHaveText("38.5%");
  await expect(button(p, "Member BC").locator("line").last()).toHaveAttribute(
    "stroke",
    "var(--green)",
  );
  await capture("utilization");
});
