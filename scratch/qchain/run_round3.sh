#!/usr/bin/env bash
# Round 3, Table 4.5 re-run: Falcon vs ECDSA with application-level
# fragmentation (default on) and full signatures (--fullSigs=true: every
# transaction incl. Kafka padding signed, binary 666 B / 64 B signatures).
#   ./scratch/qchain/run_round3.sh [output-dir] [num-seeds] [parallel-jobs]
# Run from the ns-3 root after ./ns3 build qchain-simulator.
set -u
OUT=${1:-thesis-results/round3/runs}
NSEEDS=${2:-10}
PAR=${3:-6}
BIN=build/scratch/qchain/ns3-dev-qchain-simulator-default
export LD_LIBRARY_PATH=$PWD/build/lib
jobs=()
for s in $(seq 1 "$NSEEDS"); do
  for tx in 500 250 200 150 100 75 50 25 15 10; do
    for fal in true false; do
      name=$([ $fal = true ] && echo falcon || echo ecdsa)
      jobs+=("sigcmp ${name}_tx$tx s$s --txCount=$tx --UseFalcon=$fal --roundInterval=3.0 --time=300 --gossipFanout=3 --byzantine=false --fragment=true --fullSigs=true --RngRun=$s")
    done
  done
done
run() {
  exp=$1; cfg=$2; seed=$3; shift 3
  d=$OUT/$exp/${cfg}_$seed; mkdir -p "$d"
  $BIN "$@" --outputFile=$d/blocks.csv --attackOutputFile=$d/attack_ts.csv \
       --roundLog=$d/rounds.csv > $d/stdout.txt 2>&1
  echo "$exp/${cfg}_$seed exit=$?"
}
export -f run; export OUT BIN
printf '%s\n' "${jobs[@]}" | xargs -P "$PAR" -I{} bash -c 'run {}'
