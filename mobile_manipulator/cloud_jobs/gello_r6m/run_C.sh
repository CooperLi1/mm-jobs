#!/bin/bash
# GELLO rev6i stage C. From the repo root: bash mobile_manipulator/cloud_jobs/gello_r6m/run_C.sh
# Starts the stage DETACHED (setsid nohup) and returns at once; poll mobile_manipulator/cloud_jobs/gello_r6m/stage_C/steps.txt until stage_C/DONE exists.
ROOT=$(pwd)/mobile_manipulator; mkdir -p $ROOT/cloud_jobs/gello_r6m/stage_C
setsid nohup bash $ROOT/cloud_jobs/gello_r6m/stage_C.sh $ROOT > $ROOT/cloud_jobs/gello_r6m/stage_C/runner.log 2>&1 < /dev/null &
echo "stage C started detached, pid $!"
