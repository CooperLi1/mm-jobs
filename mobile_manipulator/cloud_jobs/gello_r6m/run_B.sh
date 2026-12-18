#!/bin/bash
# GELLO rev6i stage B. From the repo root: bash mobile_manipulator/cloud_jobs/gello_r6m/run_B.sh
# Starts the stage DETACHED (setsid nohup) and returns at once; poll mobile_manipulator/cloud_jobs/gello_r6m/stage_B/steps.txt until stage_B/DONE exists.
ROOT=$(pwd)/mobile_manipulator; mkdir -p $ROOT/cloud_jobs/gello_r6m/stage_B
setsid nohup bash $ROOT/cloud_jobs/gello_r6m/stage_B.sh $ROOT > $ROOT/cloud_jobs/gello_r6m/stage_B/runner.log 2>&1 < /dev/null &
echo "stage B started detached, pid $!"
