import json
import subprocess
from pathlib import Path

import numpy as np
import openseespy.opensees as ops

from structura import cargar_modelo, resolver

ROOT = Path(__file__).resolve().parents[2]


def independent(model):
    ops.wipe()
    ops.model("basic", "-ndm", 2, "-ndf", 2)
    tags = {}
    for i, n in enumerate(model["nodes"], 1):
        tags[n["id"]] = i
        ops.node(i, n["x"], n["y"])
    for s in model["supports"]:
        kind = s["type"]
        if kind == "rodillo":
            kind += "_" + s["direction"]
        ops.fix(tags[s["node"]], *{"fijo": (1, 1), "rodillo_y": (0, 1), "rodillo_x": (1, 0)}[kind])
    for i, b in enumerate(model["bars"], 1):
        ops.uniaxialMaterial("Elastic", i, b["E"])
        ops.element("Truss", i, tags[b["i"]], tags[b["j"]], b["A"], i)
    ops.timeSeries("Linear", 1)
    ops.pattern("Plain", 1, 1)
    for load in model["loads"]:
        ops.load(tags[load["node"]], load.get("fx", 0), load.get("fy", 0))
    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0)
    ops.algorithm("Linear")
    ops.analysis("Static")
    if ops.analyze(1) != 0:
        raise RuntimeError("OpenSees")
    ops.reactions()
    return {
        "u": [ops.nodeDisp(t) for t in tags.values()],
        "r": [ops.nodeReaction(t) for t in tags.values()],
        "axial": [ops.eleResponse(i, "axialForce") for i in range(1, len(model["bars"]) + 1)],
    }


def oracle(model):
    s = resolver(cargar_modelo(model))
    return {
        "u": [s.desplazamientos[n["id"]] for n in model["nodes"]],
        "r": [s.reacciones.get(n["id"], (0, 0)) for n in model["nodes"]],
        "axial": [s.axiales[b["id"]] for b in model["bars"]],
    }


if __name__ == "__main__":
    names = ["triangular", "pratt", "hiperestatica"]
    data = subprocess.check_output(
        ["node", "web/tests/bench.mjs", "fixtures", *(f"ejemplos/{name}.json" for name in names)],
        cwd=ROOT,
    )
    for model, wasm in json.loads(data):
        for method in (independent, oracle):
            errors = {}
            for field, expected in method(model).items():
                expected = np.ravel(expected)
                np.testing.assert_allclose(wasm[field], expected, rtol=1e-6,
                                           atol=1e-10 if field == "u" else 1e-8, equal_nan=False)
                errors[field] = "%.3g" % np.max(np.abs(wasm[field] - expected))
            print(len(model["nodes"]), method.__name__, errors)
