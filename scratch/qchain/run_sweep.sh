#!/usr/bin/env bash
# run_sweep.sh
# Runs the Falcon-PBFT-Kafka NS-3 simulation 17 times,
# sweeping txPerRound from 3 to 19 (matching Kim et al. 2024 Table 4a).
#
# Usage (from your NS-3 source root):
#   bash scratch/qchain/run_sweep.sh
#   bash scratch/qchain/run_sweep.sh --topology=star
#
# Output files (appended row by row):
#   tps.csv, latency.csv, consensus.csv, energy.csv,
#   finality.csv, compression.csv
#
# Each CSV row format: txPerRound,value

set -euo pipefail

TOPOLOGY=${1:-"--topology=mesh"}
SIM_TIME=200
NUM_NODES=10

# Binary path — adjust if your ns3 build uses a different location
NS3_BIN="./ns3"

# Clear existing CSVs so we start fresh
for f in tps.csv latency.csv consensus.csv energy.csv \
          finality.csv compression.csv; do
    > "$f"
    echo "Cleared $f"
done

echo "============================================"
echo " Falcon-PBFT-Kafka Sweep  (tx 3 -> 19)"
echo " Topology : $TOPOLOGY"
echo " Sim time : ${SIM_TIME}s per run"
echo " Nodes    : $NUM_NODES"
echo "============================================"

for N in $(seq 3 19); do
    echo ""
    echo "--- Run N=$N ---"
    $NS3_BIN run "qchain-simulator \
        --txPerRound=$N \
        --nodes=$NUM_NODES \
        --time=$SIM_TIME \
        $TOPOLOGY" 2>&1 | grep -E "(SUMMARY|ERROR|WARN)" || true
done

echo ""
echo "============================================"
echo " Sweep complete. CSV files:"
for f in tps.csv latency.csv consensus.csv energy.csv \
          finality.csv compression.csv; do
    ROWS=$(wc -l < "$f")
    echo "  $f  ($ROWS rows)"
done
echo "============================================"
