"""Rebuild all four Avyagraha graphics into docs/assets/ga/ (run from anywhere with /opt/anaconda3/bin/python)."""
import runpy, pathlib
here = pathlib.Path(__file__).resolve().parent
for s in ["ga_partA.py", "ga_partB.py", "ga_partE.py", "roadmap.py"]:
    runpy.run_path(str(here / s), run_name="__main__")
