#!/usr/bin/env bash
# K6: kill one Dask worker pod mid-run. Dask must re-run its task elsewhere and the histogram must not change.
# Needs `make k8s-up` and the full-file results/hist_columnar.txt (`make plots`). Run from the repo root.
set -euo pipefail
kubectl scale daskworkergroup hep-default --replicas=2
kubectl port-forward svc/hep-scheduler 8786:8786 >/dev/null &
pf=$!
trap 'kill $pf' EXIT
sleep 3
python -m src.impl_dask --scheduler tcp://localhost:8786 --workers 2 \
  --input /data/Run2012BC_DoubleMuParked_Muons.root --output results/hist_k8s_killed.txt &
run=$!
sleep 10 # mid-run: 2 workers take ~18 s
victim=$(kubectl get pod -l dask.org/component=worker -o name | head -1)
kubectl delete "$victim" --wait=false
wait $run
kubectl logs deploy/hep-scheduler | grep -i -E 'remove worker|lost|retire|close' | tail -4
cmp results/hist_k8s_killed.txt results/hist_columnar.txt && echo "IDENTICAL after killing $victim"
