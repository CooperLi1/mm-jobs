#!/bin/bash
# Setup script for the Claude Code cloud environment (paste into the environment's "Setup script" box).
# Gives cloud sessions the same CAD/FEA toolchain as this Mac's cadquery-workshop venv.
set -e
apt-get update -qq
apt-get install -y -qq libgl1 libglu1-mesa libxrender1 libxcursor1 libxft2 libxinerama1 libxi6 libxkbcommon0 >/dev/null
apt-get install -y -qq libsuitesparse-dev xvfb >/dev/null
python3 -m pip install -q "cadquery==2.8.0" gmsh scikit-fem meshio numpy scipy pyamg scikit-sparse
python3 -c "import cadquery, gmsh, skfem; print('cad toolchain ok', cadquery.__version__)"
