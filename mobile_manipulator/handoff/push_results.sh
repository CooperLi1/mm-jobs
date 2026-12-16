#!/bin/bash
# Push one cloud job's output folder to the PRIVATE repo CooperLi1/mm-results
# as branch results/<job>. Needs MM_RESULTS_TOKEN in the cloud environment
# (fine-grained token, mm-results only, Contents read/write). Never prints it.
# usage: bash push_results.sh <job_name> <output_dir>
set -o pipefail
J="$1"; D="$2"
[ -n "$J" ] && [ -d "$D" ] || { echo "usage: push_results.sh <job> <dir>"; exit 2; }
[ -n "$MM_RESULTS_TOKEN" ] || { echo "PUSH_RESULTS: NO MM_RESULTS_TOKEN in env"; exit 3; }
W="/tmp/mmres_$J"; rm -rf "$W"; mkdir -p "$W"
cp -a "$D"/. "$W"/ || exit 4
cd "$W" || exit 4
find . -type f -size +95M -print -delete | sed 's/^/SKIPPED_OVER_95MB /'
git init -q && git checkout -q -b "results/$J" || exit 5
git add -A && git -c user.name=mm-jobs -c user.email=noreply@example.com commit -qm "results $J" || exit 6
git push -q -f "https://mm:${MM_RESULTS_TOKEN}@github.com/CooperLi1/mm-results.git" "results/$J" 2>&1 | sed "s#${MM_RESULTS_TOKEN}#***#g"
rc=$?
[ $rc -eq 0 ] && echo "PUSH_RESULTS OK results/$J $(git rev-parse --short HEAD) files=$(git ls-files | wc -l)" || echo "PUSH_RESULTS FAILED rc=$rc"
exit $rc
