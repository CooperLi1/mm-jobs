# shared setup: fresh cq sources from this job (src/), frozen inputs (joint_chain md5 6f9330f6..., nunchuk scan, hub r2 STEP)
J=$ROOT/cloud_jobs/gello_r6p; CQ=$ROOT/gello/cq
mkdir -p $CQ/r6n_tools $ROOT/gello/pcb/joint_chain_r2 $ROOT/gello/pcb/hub_r2
cp $J/src/*.py $CQ/; cp $J/src/r6n_tools/pk.py $CQ/r6n_tools/
cp $J/inputs/nunchuk_scan_sections.json $CQ/; cp $J/inputs/joint_chain.step $ROOT/gello/pcb/joint_chain_r2/; cp $J/inputs/hub_r2.step $ROOT/gello/pcb/hub_r2/
cd $CQ; mkdir -p out; export MPLBACKEND=Agg KEEPOUT=1
step() { n=$(echo "$*" | cut -c1-40 | tr ' ./=' '____'); t0=$(date +%s); env $ENVX python3 $* > $OUT/log_$n.txt 2>&1; rc=$?; echo "$* rc=$rc $(( $(date +%s) - t0 ))s" | tee -a $OUT/steps.txt; tail -5 $OUT/log_$n.txt; }
