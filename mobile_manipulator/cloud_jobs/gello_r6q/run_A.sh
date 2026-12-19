set -u; ENVX=""; source $ROOT/cloud_jobs/gello_r6q/common.sh
step leader_arm.py park; step check_arm.py; step check_assembly.py; step r6n_tools/pk.py; step render_pretty.py r6q park
cp out/*.json $OUT/ 2>/dev/null; cp out/pretty_r6q_* $OUT/ 2>/dev/null; cp r6n_tools/out/pk.json $OUT/ 2>/dev/null; mkdir -p $OUT/parts; cp out/parts/rest_post.step out/parts/rest_stand.step $OUT/parts/ 2>/dev/null; true
