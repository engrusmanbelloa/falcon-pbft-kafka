#!/usr/bin/env bash
# Eligibility experiments. Run from the ns-3 root after ./ns3 build qchain-simulator.
#   ./scratch/qchain/run_eligibility.sh [output-dir] [num-seeds]
# Fixed setup: 20 nodes, f=6, tau=3.0 s, 15 tx/block, 600 s, mesh,
# clearMempool=false (same as the existing byz_test / byz_clean runs).
#
#   (a)   clean_off / clean_on          fault-free, eligibility off / on
#   (b,d) byz_off                       6 tampering Byzantine primaries, eligibility off
#   (b,c) byz_on_K{20,50,100}           same, eligibility on with K = 20/50/100
#   (e)   withhold_off / withhold_on    withholding primaries (exercises M)
#   (e)   equiv_off / equiv_on          equivocating voters (exercises C)
set -u
OUT=${1:-eligibility-results/runs}
NSEEDS=${2:-10}
BIN=build/scratch/qchain/ns3-dev-qchain-simulator-default
export LD_LIBRARY_PATH=$PWD/build/lib
COMMON="--nodes=20 --topology=mesh --txCount=15 --roundInterval=3.0 --time=600 --clearMempool=false"
jobs=()
for s in $(seq 1 "$NSEEDS"); do
  jobs+=("clean_off_s$s --byzantine=false --eligibility=false --RngRun=$s")
  jobs+=("clean_on_s$s --byzantine=false --eligibility=true --K=50 --RngRun=$s")
  jobs+=("byz_off_s$s --byzantine=true --byzMode=tamper --eligibility=false --RngRun=$s")
  for K in 20 50 100; do
    jobs+=("byz_on_K${K}_s$s --byzantine=true --byzMode=tamper --eligibility=true --K=$K --RngRun=$s")
  done
  jobs+=("withhold_off_s$s --byzantine=true --byzMode=withhold --eligibility=false --RngRun=$s")
  jobs+=("withhold_on_s$s --byzantine=true --byzMode=withhold --eligibility=true --K=50 --RngRun=$s")
  jobs+=("equiv_off_s$s --byzantine=true --byzMode=equivocate --eligibility=false --RngRun=$s")
  jobs+=("equiv_on_s$s --byzantine=true --byzMode=equivocate --eligibility=true --K=50 --RngRun=$s")
done
run() {
  name=$1; shift; d=$OUT/$name; mkdir -p "$d"
  # Every output, including the quantum-attack time series that SampleMetrics()
  # writes by default to ./quantum_attack_timeseries.csv, goes into the run dir.
  $BIN $COMMON "$@" --outputFile=$d/blocks.csv --roundLog=$d/rounds.csv \
       --attackOutputFile=$d/attack_ts.csv \
       --hashLog=$d/hash.csv > $d/stdout.txt 2>&1
  echo "$name exit=$?"
}
export -f run; export OUT BIN COMMON
printf '%s\n' "${jobs[@]}" | xargs -P 6 -I{} bash -c 'run {}'
