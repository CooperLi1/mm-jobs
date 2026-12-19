set -u; ENVX="PAIR_HANDED_ONLY=rest_saddle,rest_stand"; source $ROOT/cloud_jobs/gello_r6p/common.sh
step pair.py; cp out/pair_* $OUT/ 2>/dev/null; mkdir -p $OUT/parts_R; cp out/parts_R/rest_saddle_R.step $OUT/parts_R/ 2>/dev/null; true
