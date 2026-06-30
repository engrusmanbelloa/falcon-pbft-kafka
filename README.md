# Falcon-PBFT-Kafka: Quantum-Resilient Blockchain Model for Telecommunications Infrastructure

`Falcon-PBFT-Kafka` is an NS-3 simulation framework designed to evaluate and benchmark a post-quantum (PQ) resilient blockchain architecture tailored for high-throughput, low-latency telecommunications infrastructure. The model combines a Practical Byzantine Fault Tolerant (PBFT) state machine with a Kafka-based sequencing layer, replacing classical ECDSA signatures with post-quantum **Falcon-512** digital signatures.

This repository serves as the empirical validation framework for analyzing the throughput (TPS), latency, and computational/network overhead trade-offs induced by shifting to lattice-based cryptography under quantum-attack scenarios.

---

## Architecture Overview

Modern telecommunication infrastructures (e.g., 5G network slicing, inter-carrier settlements) require deterministic processing and strict fault tolerance. This framework splits responsibilities across two main layers:

1. **Sequencing Layer (Kafka):** Handles high-throughput transaction ingestion, ordering, and batching to minimize overhead at the consensus layer.
2. **Consensus Layer (PBFT State Machine):** Implements `Pre-Prepare`, `Prepare`, and `Commit` consensus phases among nodes (`QChainNode`) to guarantee Byzantine fault tolerance ($3f + 1$ validation paradigm).

### Cryptographic Benchmark Specs

- **Classical Baseline:** ECDSA (`secp256k1`), 64-byte signature overhead.
- **Post-Quantum Layer:** Falcon-512, 666-byte signature overhead.

---

## Repository Structure

```text
├── qchain-node.h          # Header defining transaction/block structures and QChainNode class
├── qchain-node.cc         # Core application logic for PBFT state transitions and crypto metrics
├── qchain-helper.h        # Topology and simulation helper class definition
├── qchain-helper.cc       # Implementation of automated node installation and connection setup
├── qchain-simulator.cc    # Main simulation entry point containing network parameters and CLI configurations
├── plot-results.py        # Python script for processing CSV metrics and rendering matplotlib plots
├── ecdsa_baseline.csv     # Benchmarking results for the classical cryptographic network layout
└── falcon_actual.csv      # Benchmarking results generated during post-quantum execution

```

---

## Prerequisites & Dependencies

### Network Simulation

- **NS-3** (v3.40 or compatible version recommended)
- **C++ Compiler** (GCC supporting C++17 or later)
- **OpenSSL** (For SHA-256 hash calculations)

### Data Visualization

- **Python 3.8+**
- Dependencies listed in `requirements.txt`:

```bash
pip install matplotlib pandas numpy networkx

```

---

## Installation & Build Instructions

1. **Clone the Repository** Into Your NS-3 `contrib/` or `scratch/` directory:

```bash
cd ns-3-dev/scratch
git clone https://github.com/your-username/pbft-kafka.git
cd pbft-kafka

```

2. **Configure and Build NS-3:**
   Navigate back to the root NS-3 directory to run configure and build commands:

```bash
cd ../../
./ns3 configure --enable-examples --enable-tests
./ns3 build

```

---

## Running Simulations

The `qchain-simulator` entry point exposes customizable CLI parameters to stress-test the framework under varying conditions.

### 1. Run Classical ECDSA Baseline

Execute the simulation with Falcon turned off to measure baseline throughput and propagation delay:

```bash
./ns3 run "qchain-simulator --nodes=20 --txCount=15 --useFalcon=false --outputFile=ecdsa_baseline.csv"

```

### 2. Run Falcon-512 Post-Quantum Mode

Execute the simulation with Falcon turned on to capture performance impact due to signature size variations:

```bash
./ns3 run "qchain-simulator --nodes=20 --txCount=15 --useFalcon=true --outputFile=falcon_actual.csv"

```

### Available CLI Flags

- `--nodes`: Total number of consensus participants (Default: `20`).
- `--time`: Simulation runtime in seconds (Default: `300.0`).
- `--topology`: Network architecture setup (`mesh`, `star`, `ring`).
- `--txCount`: Batch size per Kafka-ordered block round (Default: `15`).
- `--roundInterval`: Duration of the consensus triggering window (Default: `3.0`).
- `--useFalcon`: Boolean flag to alternate between Falcon-512 and ECDSA.
- `--quantumAttackActive`: Simulates an active adversarial environment targeting vulnerability windows.

---

## Data Visualization & Plotting

To compile data from your simulation outputs and evaluate parameters like TPS, Finality Latency, and Network Capacity Load, run the visualization script:

```bash
python3 plot-results.py

```

The script processes raw entries inside `ecdsa_baseline.csv` and `falcon_actual.csv` to construct high-fidelity comparative charts comparing transaction throughput deterioration alongside increased payload stresses.

---

## Theoretical Bounds vs Empirical Validation

The framework is designed to test the mathematical hypothesis regarding lattice-based signature scaling inside telecommunications channels.

The relationship between signature size expansion and the maximum operational capacity bound is modeled as:

$$TPS_{falcon} = TPS_{theoretical} \times \left(1 - \frac{E_{ECDSA}}{E_{falcon}}\right)$$

Where the physical expansion of packets from $64\text{ bytes}$ (ECDSA) to $666\text{ bytes}$ (Falcon-512) introduces network propagation decay parameters tracked actively inside each node's internal state structures (`NodeStats`).

---

## License

This project is licensed under the MIT License - see the [LICENSE](https://www.google.com/search?q=LICENSE) file for details.
