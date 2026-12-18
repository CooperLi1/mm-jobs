#!/bin/bash
# GELLO rev6i stage D. From the repo root: bash mobile_manipulator/cloud_jobs/gello_r6m/run_D.sh
# Starts the stage DETACHED (setsid nohup) and returns at once; poll mobile_manipulator/cloud_jobs/gello_r6m/stage_D/steps.txt until stage_D/DONE exists.
ROOT=$(pwd)/mobile_manipulator; mkdir -p $ROOT/cloud_jobs/gello_r6m/stage_D
setsid nohup bash $ROOT/cloud_jobs/gello_r6m/stage_D.sh $ROOT > $ROOT/cloud_jobs/gello_r6m/stage_D/runner.log 2>&1 < /dev/null &
echo "stage D started detached, pid $!"
