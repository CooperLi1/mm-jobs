set -u; ENVX="SWEEP_PART=2"; source $ROOT/cloud_jobs/gello_r6q/common.sh
step sweep_check.py; cp out/sweep_*.json $OUT/ 2>/dev/null; true
