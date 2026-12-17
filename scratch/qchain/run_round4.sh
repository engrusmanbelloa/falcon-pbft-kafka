#!/usr/bin/env bash
# Round 4: re-run every Chapter 4 result set with --fullSigs=true (binary
# signatures, every tx signed) and --propCols=true (proposal-anchored
# finality/TPS/latency columns), seeds 1..N. Otherwise identical to
# run_thesis.sh (same configurations).
#   ./scratch/qchain/run_round4.sh [output-dir] [num-seeds] [parallel-jobs]
# Run from the ns-3 root after ./ns3 build qchain-simulator.
# Each run writes ALL its outputs into its own directory
#   <out>/<experiment>/<config>_s<seed>/{blocks.csv,attack_ts.csv,rounds.csv,stdout.txt}
# Configurations reproduce the ones that produced the thesis numbers
# (commands.bash and the committed CSVs; see THESIS_NUMBERS.md, "Sources").
set -u
OUT=${1:-thesis-results/round4/runs}
NSEEDS=${2:-10}
PAR=${3:-6}
BIN=build/scratch/qchain/ns3-dev-qchain-simulator-default
export LD_LIBRARY_PATH=$PWD/build/lib
jobs=()
add() { jobs+=("$*"); }
for s in $(seq 1 "$NSEEDS"); do
  R="--RngRun=$s"
  # Finality vs validators (Table 4.4, Fig 4.5): 15 tx, tau=2.0 s, 60 s, fault-free
  for n in 50 20 10 5; do
    add "finality n$n s$s --nodes=$n --txCount=15 --roundInterval=2.0 --time=60 --gossipFanout=3 --byzantine=false $R"
  done
  # Falcon vs ECDSA (Table 4.5, Fig 4.6): tau=3.0 s, 300 s, fault-free
  for tx in 500 250 200 150 100 75 50 25 15 10; do
    add "sigcmp falcon_tx$tx s$s --txCount=$tx --UseFalcon=true  --roundInterval=3.0 --time=300 --gossipFanout=3 --byzantine=false $R"
    add "sigcmp ecdsa_tx$tx s$s --txCount=$tx --UseFalcon=false --roundInterval=3.0 --time=300 --gossipFanout=3 --byzantine=false $R"
  done
  # Latency vs load: tau=0.5 s, 60 s
  for tx in 1000 500 250 100 50; do
    add "latload tx$tx s$s --txCount=$tx --roundInterval=0.5 --time=60 --gossipFanout=3 --byzantine=false $R"
  done
  # TPS / latency / energy sweep vs PQ-DPoL (Tables 4.1-4.3, Figs 4.2-4.4)
  for tx in $(seq 3 19); do
    add "sweep tx$tx s$s --txCount=$tx --roundInterval=3.0 --time=300 --gossipFanout=3 --byzantine=false $R"
  done
  # Topology (Fig 4.1): 15 tx, tau=3.0 s, 300 s, clearMempool=false, fault-free
  for t in mesh star ring; do
    add "topology $t s$s --topology=$t --txCount=15 --roundInterval=3.0 --time=300 --clearMempool=false --byzantine=false $R"
  done
  # Quantum attack (Fig 4.11): attack at 150 s of 300 s, f=6 Byzantine (default)
  for fal in true false; do
    add "quantum falcon_$fal s$s --txCount=15 --roundInterval=3.0 --time=300 --UseFalcon=$fal --quantumAttackTime=150 --sampleInterval=30 $R"
  done
  # Byzantine (Fig 4.10, Section 4.3.1): 600 s, clearMempool=false
  add "byzantine clean s$s --txCount=15 --roundInterval=3.0 --time=600 --clearMempool=false --byzantine=false $R"
  add "byzantine tamper_off s$s --txCount=15 --roundInterval=3.0 --time=600 --clearMempool=false --byzantine=true --byzMode=tamper --eligibility=false $R"
  add "byzantine tamper_on s$s --txCount=15 --roundInterval=3.0 --time=600 --clearMempool=false --byzantine=true --byzMode=tamper --eligibility=true --K=50 $R"
done
run() {
  exp=$1; cfg=$2; seed=$3; shift 3
  d=$OUT/$exp/${cfg}_$seed; mkdir -p "$d"
  $BIN "$@" --fullSigs=true --propCols=true --outputFile=$d/blocks.csv --attackOutputFile=$d/attack_ts.csv \
       --roundLog=$d/rounds.csv > $d/stdout.txt 2>&1
  echo "$exp/${cfg}_$seed exit=$?"
}
export -f run; export OUT BIN
printf '%s\n' "${jobs[@]}" | xargs -P "$PAR" -I{} bash -c 'run {}'
