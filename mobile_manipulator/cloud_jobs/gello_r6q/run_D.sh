set -u; ENVX="PAIR_HANDED_ONLY=rest_post,rest_stand"; source $ROOT/cloud_jobs/gello_r6q/common.sh
step pair.py; cp out/pair_* $OUT/ 2>/dev/null; mkdir -p $OUT/parts_R; cp out/parts_R/rest_stand_R.step out/parts_R/rest_post_R.step $OUT/parts_R/ 2>/dev/null; true
