"""Lightweight release smoke test that does not start network services."""

import compileall
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> int:
    ok = compileall.compile_dir(str(ROOT), quiet=1, rx=re.compile(r"[\\/]venv[\\/]"))
    if not ok:
        print("ERROR: Python source compilation failed.")
        return 1

    sys.path.insert(0, str(ROOT))
    from Models.ObjectType import ObjectType
    from Models.Algorithm import Algorithm
    from Models.Pipeline import Pipeline
    from catalog.algorithm_catalog import AlgorithmCatalog

    raw = ObjectType("RawData")
    clean = ObjectType("CleanData")
    alg = Algorithm("clean", raw, clean)
    catalog = AlgorithmCatalog()
    catalog.add_algorithm(alg)
    pipeline = Pipeline(raw)
    pipeline.add_step(catalog.get_by_input(raw)[0])
    assert pipeline.get_last_output() == clean

    print("CAPPERI smoke test: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
