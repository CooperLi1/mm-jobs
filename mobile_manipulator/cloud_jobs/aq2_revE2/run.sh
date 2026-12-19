set -e
cd $ROOT/actuator/cad
python3 -u aq2.py out2 2>&1 | tee $OUT/build.log
python3 tools/render_aq2.py out2
cp -r out2/renders out2/summary.json $OUT/ 2>/dev/null || cp -r out2 $OUT/
