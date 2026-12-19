#!/bin/bash
# GELLO rev6i stage A. From the repo root: bash mobile_manipulator/cloud_jobs/gello_r6n/run_A.sh
# Starts the stage DETACHED (setsid nohup) and returns at once; poll mobile_manipulator/cloud_jobs/gello_r6n/stage_A/steps.txt until stage_A/DONE exists.
ROOT=$(pwd)/mobile_manipulator; mkdir -p $ROOT/cloud_jobs/gello_r6n/stage_A
setsid nohup bash $ROOT/cloud_jobs/gello_r6n/stage_A.sh $ROOT > $ROOT/cloud_jobs/gello_r6n/stage_A/runner.log 2>&1 < /dev/null &
echo "stage A started detached, pid $!"
