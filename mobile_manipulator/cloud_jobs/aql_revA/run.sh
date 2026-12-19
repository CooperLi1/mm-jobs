set -e
cd $ROOT/actuator/cad
python3 -u aql.py out_aql 2>&1 | tee $OUT/build.log
python3 tools/render_aq2.py out_aql
cp -r out_aql $OUT/out_aql
