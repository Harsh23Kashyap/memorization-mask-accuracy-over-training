"""Clean rerun of the sealed runner into a new results directory; run_extension.py itself is unchanged."""
import importlib.util
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(PKG, "results", sys.argv[1])
if os.path.exists(out):
    raise SystemExit(f"{out} exists; reruns never overwrite")
spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts", "run_extension.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.OUT_DIR = out
mod.main()
