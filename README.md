# TriageFlow

### Emergency Department Patient Prioritization Simulator

TriageFlow is an interactive educational application comparing an unsorted-list priority queue and a manually implemented binary max-heap through simulated hospital patient prioritization.

Developed for CSCI 311: Algorithms Analysis at Stetson University.

## Research Question

How does a heap-based priority queue compare with an unsorted-list priority queue for inserting and retrieving hospital patients as the number of patient records increases?

## Key Results

- 300 advanced algorithm trials across 60 configurations.
- 16 automated test methods passed.
- All 300 recorded benchmark correctness checks passed.
- 144.43x heap speedup at 10,000 patients in the advanced random scenario.
- 49,995,000 list comparisons versus 234,503 heap comparisons in that scenario (99.53% fewer comparisons).
- Exact agreement between measured and theoretical list removal comparison counts.

## Application Features

| Page | Features |
|---|---|
| Patient Management | Synthetic patient registration, urgency assignment, processing history, random and demonstration scenarios |
| Algorithm Visualizer | Actual binary heap structure, internal arrays, algorithm agreement and heap invariant checks |
| Performance Lab | Original benchmark results, live experiments, insertion/removal charts and CSV download |
| Advanced Analytics | Scenario and population selectors, runtime, operation counts, peek latency, memory, variability, theoretical growth and raw data downloads |

## Algorithm Design

Each patient has an identifier, simulated name, urgency (1–5) and arrival order. Higher urgency receives priority; earlier arrivals break ties. The priority key is `(urgency, -arrival_order)`.

The unsorted list appends patients and scans the queue to locate the highest priority. The binary max-heap stores patients in an array-based complete binary tree and restores its invariant using iterative heapify-up and heapify-down. The heap is implemented manually without `heapq`.

## Complexity Analysis

| Operation | Unsorted List | Binary Max-Heap |
|---|---|---|
| Insertion | O(1) amortized | O(log n) amortized upper bound |
| Peek | Θ(n) | Θ(1) |
| Removal | Θ(n) | O(log n) amortized upper bound |
| Insert and drain n patients | Θ(n²) | O(n log n) |
| Total storage | Θ(n) | Θ(n) |
| Auxiliary space per operation | O(1) | O(1) |

Auxiliary space excludes backing-array resizing. The exact number of priority comparisons required to drain an unsorted list is n(n−1)/2.

## Experimental Methodology

The advanced benchmark evaluates six population sizes (100, 500, 1,000, 2,000, 5,000 and 10,000), five input scenarios, two algorithms and five trials per configuration. Both algorithms receive identical synthetic records within each trial. Seeded generation supports reproducibility, and execution order alternates between trials.

| Scenario | Description |
|---|---|
| Random | Uniform random urgency from 1 to 5 |
| Ascending | Increasing urgency |
| Descending | Decreasing urgency |
| Identical | All patients have urgency 3 |
| Critical Burst | Clusters of critical patients among lower-urgency arrivals |

Runtime is measured using the original implementations. Separate instrumented implementations count priority comparisons, swaps, reference shifts and heapify iterations. Peek latency averages 100 requests per trial. Memory is measured separately using tracemalloc during queue construction, excluding preallocated patient objects. Total runtime excludes peek. Results include medians, minimums, maximums and sample standard deviations.

## Advanced Experimental Results

Median insertion-plus-removal runtime at 10,000 patients, measured locally on a MacBook Air:

| Scenario | List (ms) | Heap (ms) | Speedup |
|---|---:|---:|---:|
| Random | 3562.66 | 24.67 | 144.43x |
| Ascending | 3457.50 | 25.60 | 135.05x |
| Descending | 3438.64 | 23.49 | 146.41x |
| Identical | 3461.55 | 23.57 | 146.87x |
| Critical Burst | 3513.58 | 24.49 | 143.47x |

The list performs exactly 49,995,000 priority comparisons when draining 10,000 patients, regardless of the tested distribution. The heap performs substantially fewer comparisons. Both queues exhibit linear storage requirements. The list remains attractive for inexpensive insertion, while the heap scales better for repeated priority retrieval and removal.

The original benchmark is retained separately in `results.csv`; it recorded a 141.17x speedup at 10,000 patients. Timing differences between runs are expected.

## Screenshots

### Patient Management
![Patient Management](screenshots/dashboard.png)

### Algorithm Visualizer
![Heap Visualizer](screenshots/heap-visualizer.png)

### Original Performance Lab
![Total Runtime](screenshots/total-execution-time.png)
![Insertion and Removal](screenshots/insertion-removal-time.png)
![Speedup](screenshots/speedup.png)

### Advanced Runtime
![Advanced Runtime](screenshots/advanced-runtime.png)

### Operation Counts
![Operation Counts](screenshots/operation-counts.png)

### Peek Performance
![Peek Performance](screenshots/peek-performance.png)

### Memory Analysis
![Memory Analysis](screenshots/memory-analysis.png)

### Runtime Variability
![Runtime Variability](screenshots/runtime-variability.png)

### Theory vs Experiment
![Theory Validation](screenshots/theory-validation.png)

## Installation

```bash
git clone https://github.com/tapskarumm/triageflow.git
cd triageflow
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

## Run the Application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Run Correctness Tests

```bash
python -m unittest discover -v
```

The 16 test methods cover empty and single-patient queues, priority selection, FIFO ties, non-destructive peek, critical arrivals, random populations, all five distributions, interleaved operations, heap invariants, exact comparison counts and counter reset.

## Reproduce Experiments

```bash
python benchmark.py
python advanced_benchmark.py
```

The advanced benchmark may take several minutes or longer. Running the benchmarks regenerates their CSV outputs.

| File | Contents |
|---|---|
| `results.csv` | Original benchmark summary |
| `advanced_results.csv` | 60 advanced configuration summaries |
| `advanced_raw_results.csv` | 300 individual algorithm trials |

## Project Structure

```text
triageflow/
├── .streamlit/config.toml
├── screenshots/
├── algorithms.py
├── instrumented_algorithms.py
├── app.py
├── advanced_dashboard.py
├── benchmark.py
├── advanced_benchmark.py
├── test_algorithms.py
├── test_advanced_algorithms.py
├── results.csv
├── advanced_results.csv
├── advanced_raw_results.csv
├── requirements.txt
├── .gitignore
└── README.md
```

## Technology Stack

Python, Streamlit, Pandas, Matplotlib, unittest, tracemalloc, Git and GitHub.

## Limitations and Future Work

- Synthetic records and manually assigned urgency do not model real clinical decisions.
- Sustained high-priority arrivals may cause starvation; priority aging could address this.
- Timings depend on hardware, interpreter and system workload; very small peek timings are sensitive to measurement overhead.
- Memory measurements describe additional traced Python allocations during construction, not total application memory.
- Five trials provide descriptive variability, not confidence intervals.
- The benchmark uses batch insertion and removal rather than a realistic continuous arrival workload.
- Future extensions include dynamic priority updates, persistent storage, multiple treatment stations and a five-bucket FIFO priority queue for the fixed urgency range.

## Disclaimer

TriageFlow is an educational algorithm analysis simulation, not a clinical decision-making system. It must not be used for real-world medical triage.

## Author

Tapiwa Karumekayi — Computer Science, Stetson University

CSCI 311: Algorithms Analysis | Fall 2026
