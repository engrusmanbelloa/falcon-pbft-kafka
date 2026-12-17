# 1. PQ-DPoL Baseline (TPS & Energy vs 3-19 Tx)
for i in {3..19}; do ./ns3 run "qchain-simulator --txCount=$i --outputFile=pq_dpol_baseline.csv"; done

# PQ-DPoL baseline (txCount 3-19, roundInterval=3s for comparison)
rm -f pq_dpol_baseline.csv
for i in {3..19}; do
  ./ns3 run "qchain-simulator --txCount=$i \
    --roundInterval=3.0 --gossipFanout=3 \
    --outputFile=pq_dpol_baseline.csv"
done

# 2. High Throughput Telecom (TPS & Energy up to 5000 Tx)
for i in 100 500 1000 2500 5000; do ./ns3 run "qchain-simulator --txCount=$i --roundInterval=0.5 --clearMempool=false --time=60 --outputFile=telecom_high_throughput.csv"; done

# Telecom high-throughput (roundInterval=0.5s, Kafka padding fills large blocks)
rm -f telecom_high_throughput.csv
for i in 100 500 1000 2500 5000; do
  ./ns3 run "qchain-simulator --txCount=$i \
    --roundInterval=0.5 --clearMempool=false \
    --time=60 --gossipFanout=3 \
    --outputFile=telecom_high_throughput.csv"
done

# 3. PoTE Fig 4 Node Scaling (Latency & Energy at 1000 Tx)
# (Note: 200 nodes processing 1k transactions is highly CPU intensive. Using --time=60 is highly recommended here).
for n in 5 10 20 50 100 150 200; do ./ns3 run "qchain-simulator --nodes=$n --txCount=1000 --roundInterval=0.5 --time=60 --outputFile=pote_node_scaling.csv"; done

rm -f pote_node_scaling.csv
for n in 5 10 20 50 100 150 200; do
  ./ns3 run "qchain-simulator --nodes=$n --txCount=1000 \
    --roundInterval=2 --time=60 --gossipFanout=3 \
    --byzantine=false \
    --outputFile=pote_node_scaling.csv"
done

# 4. Compression Data (Scale Tx sizes specifically for compression metrics)
for i in 1000 5000 10000 20000 50000 80000; do ./ns3 run "qchain-simulator --txCount=$i --time=60 --outputFile=compression_metrics.csv"; done

# 5. Latency Data (Scale Tx sizes specifically for latency metrics)
for i in 50 100 250 500 1000 2500 5000; do 
  ./ns3 run "qchain-simulator --txCount=$i \
    --roundInterval=0.5 --time=60 \
    --outputFile=latency_vs_load.csv" 
done

# 6. Latency vs load (network-capacity sweep)
rm -f latency_vs_load.csv
for i in 50 100 250 500 1000 2500 5000; do
  ./ns3 run "qchain-simulator --txCount=$i \
    --roundInterval=0.5 --time=60 --gossipFanout=3 \
    --outputFile=latency_vs_load.csv"
done

# 7. quantum attack simulation (Falcon vs ECDSA)

for tx in 15 25 50 75 100 150 200; do
  ./ns3 run "qchain-simulator --txCount=$tx --UseFalcon=false \
    --ecdsaSignMs=0.050 --outputFile=ecdsa_baseline.csv"
  ./ns3 run "qchain-simulator --txCount=$tx --UseFalcon=true \
    --falconSignMs=0.200 --outputFile=falcon_actual.csv"
done

# 8. Run all experiments
rm -f qa_falcon.csv qa_ecdsa.csv

./ns3 run "qchain-simulator --txCount=15 --roundInterval=3.0 --time=300 \
  --UseFalcon=true --quantumAttackTime=150 --sampleInterval=30 \
  --attackOutputFile=qa_falcon.csv"

./ns3 run "qchain-simulator --txCount=15 --roundInterval=3.0 --time=300 \
  --UseFalcon=false --quantumAttackTime=150 --sampleInterval=30 \
  --attackOutputFile=qa_ecdsa.csv"

rm -f byz_clean.csv byz_test.csv

# Byzantine vs fault-free (for the resilience figure)
rm -f byz_test.csv byz_clean.csv
./ns3 run "qchain-simulator --txCount=15 --roundInterval=3.0 --time=600 \
  --clearMempool=false --byzantine=true  --outputFile=byz_test.csv"
./ns3 run "qchain-simulator --txCount=15 --roundInterval=3.0 --time=600 \
  --clearMempool=false --byzantine=false --outputFile=byz_clean.csv"

# Topology comparison (for Figure 2.4, measured)
rm -f topo_mesh.csv topo_star.csv topo_ring.csv
for t in mesh star ring; do
  ./ns3 run "qchain-simulator --topology=$t --txCount=15 --roundInterval=3.0 \
    --time=300 --clearMempool=false --byzantine=false --outputFile=topo_$t.csv"
done

# 9. Clean and rebuild the project
rm -f telecom_high_throughput.csv
rm -f pote_node_scaling.csv
rm -f compression_metrics.csv
rm -f pq_dpol_baseline.csv
rm -f latency_vs_load.csv
rm -f ecdsa_baseline.csv
rm -f falcon_actual.csv
rm -rf build cmake-cache
./ns3 configure
./ns3 build
wc -l

# 7. Run all experiments
python3 plot-results.py

