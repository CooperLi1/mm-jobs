# splash / dust fixes (SPLASH_DUST_AUDIT.md, 12-12): rebuild base + column + carriage, exact checks, screws, fitting, arm sweep on the new lid, print files, tables, free-area table. No FEA here (fea_*.py being fixed by the coordinator). Under 3 h.
PY=$CQ_PY
"$PY" lint.py | tail -1
for m in base column carriage; do "$PY" exact.py build $m; done
for m in base column carriage; do "$PY" exact.py check $m; "$PY" conn.py $m | grep -v THIN; done
"$PY" tools.py > out/tools.log 2>&1; tail -3 out/tools.log
"$PY" joints.py > out/joints.log 2>&1; grep "to fix" out/joints.log
"$PY" light.py lower > out/lower.log 2>&1; grep "lowering" out/lower.log
"$PY" fitting.py > out/fitting.log 2>&1; tail -1 out/fitting.log; "$PY" gaps.py > out/gaps.log 2>&1; tail -1 out/gaps.log; "$PY" collar_fit.py > out/collar_fit.log 2>&1; tail -1 out/collar_fit.log
"$PY" leads.py > out/leads.log 2>&1; tail -1 out/leads.log
"$PY" splash.py > out/splash.log 2>&1; cat out/splash.log
"$PY" print_files.py > out/print_files.log 2>&1; grep Hours PRINT.md
"$PY" tables.py > out/tables.log 2>&1; tail -2 out/tables.log
for m in base column carriage all; do "$PY" draw.py $m >> out/draw.log 2>&1; done; tail -2 out/draw.log
"$PY" exact.py arm | tail -15
"$PY" exact.py gate | tail -40
