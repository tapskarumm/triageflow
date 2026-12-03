
# TriageFlow

### Emergency Department Patient Prioritization Simulator

TriageFlow is an interactive educational application that explores
the efficiency of priority queue algorithms through a simulated
hospital emergency department.

The project compares an unsorted list with a manually implemented
binary max-heap to determine how different data structures affect
patient prioritization and computational performance.

Developed for CSCI 311: Algorithms Analysis at Stetson University.

## Key Results

- 141.17x speedup using the binary max-heap at 10,000 patients.
- 99.29% reduction in total execution time at 10,000 patients.
- All eight automated correctness tests passed.
- Both algorithms produce identical patient processing orders
  in the tested scenarios.

## Features

### Patient Management
- Register simulated patients.
- Assign urgency levels from 1 to 5.
- Automatically identify the highest-priority patient.
- Process patients according to urgency and arrival order.
- Monitor waiting patients and processed patient history.
- Generate random patients and predefined demonstration scenarios.

### Algorithm Visualizer
- Interactive visualization of the binary max-heap.
- Display the internal heap array and unsorted list.
- Real-time verification of the heap invariant.
- Compare patient selection across both implementations.

### Performance Lab
- Visualize measured execution times.
- Compare insertion and removal performance.
- Run live performance benchmarks.
- Analyze algorithm speedup.
- Download experimental results as CSV files.

## Technology Stack

- Python
- Streamlit
- Pandas
- Matplotlib
- Python unittest
- Git and GitHub

## Algorithm Design

Each patient is assigned a priority based on two attributes:

1. Urgency level: higher values receive higher priority.
2. Arrival order: earlier arrivals receive priority when
   urgency levels are equal.

The priority key is represented as:

```python
(urgency, -arrival_order)
```

### Unsorted List

Patients are appended to an unsorted list. To identify the
highest-priority patient, the algorithm performs a linear search
through the waiting population.

### Binary Max-Heap

Patients are stored in an array-based complete binary tree.
The heap property ensures that every parent has priority greater
than or equal to its children.

Insertion uses heapify-up, while removal uses heapify-down
to maintain the heap property.

The binary max-heap is implemented manually without Python's
heapq library.

## Complexity Analysis

| Operation | Unsorted List | Binary Max-Heap |
|---|---|---|
| Insertion | O(1) amortized | O(log n) amortized |
| Peek | O(n) | O(1) |
| Removal | O(n) | O(log n) amortized |
| Full workload | O(n²) | O(n log n) |
| Total storage | O(n) | O(n) |
| Auxiliary space per operation | O(1) | O(1) |

The full workload consists of inserting n patients and
subsequently removing all n patients.

## Experimental Results

Experiments were conducted locally on a MacBook Air using
synthetically generated patient populations.

Each population size was evaluated over five trials.
Both algorithms received identical patient data within each trial.
Median execution times were recorded in milliseconds.

| Patients | Unsorted List (ms) | Max-Heap (ms) | Speedup |
|---:|---:|---:|---:|
| 100 | 0.3782 | 0.1288 | 2.94x |
| 500 | 16.0649 | 0.9861 | 16.29x |
| 1,000 | 33.8853 | 1.7663 | 19.18x |
| 2,000 | 138.7390 | 4.1130 | 33.73x |
| 5,000 | 874.6413 | 11.5122 | 75.98x |
| 10,000 | 3514.3525 | 24.8952 | 141.17x |

The experimental results support the theoretical complexity
analysis. As the patient population increases, the binary
max-heap demonstrates substantially better scalability.

The unsorted list remains advantageous for inexpensive
insertions, but repeated patient removal becomes increasingly
expensive as the queue grows.



## Application Screenshots

### Patient Management Dashboard

![Patient Management Dashboard](./screenshots/dashboard.png)

The interactive dashboard allows users to register patients, assign urgency levels, and process patients according to priority.

### Algorithm Visualizer

![Algorithm Visualizer](./screenshots/heap-visualizer.png)

The visualizer demonstrates how both algorithms store identical patients while maintaining the same prioritization rules.

## Performance Visualizations

### Total Execution Time

![Total Execution Time](./screenshots/total-execution-time.png)

The binary max-heap demonstrates substantially better scalability as the patient population increases.

### Insertion and Removal Performance

![Insertion and Removal](./screenshots/insertion-removal-time.png)

The unsorted list provides inexpensive insertion, while the binary max-heap provides significantly faster removal.

### Algorithm Speedup

![Algorithm Speedup](./screenshots/speedup.png)

At 10,000 patients, the binary max-heap achieves a 141.17x speedup and a 99.29% reduction in total execution time compared to the unsorted list.

## Installation

Clone the repository:

```bash
git clone https://github.com/tapskarumm/triageflow.git
cd triageflow
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Running Correctness Tests

```bash
python -m unittest test_algorithms -v
```

The test suite evaluates:

- Empty queues
- Single-patient queues
- Highest-priority selection
- Equal-priority tie-breaking
- Non-destructive peek operations
- Dynamic arrival of critical patients
- Random populations of 1,000 patients
- Preservation of the heap invariant

## Running Performance Experiments

```bash
python benchmark.py
```

Experimental results are automatically saved to results.csv.


## Project Structure

```text
triageflow/
├── .streamlit/
│   └── config.toml
├── screenshots/
│   ├── dashboard.png
│   ├── heap-visualizer.png
│   ├── insertion-removal-time.png
│   ├── speedup.png
│   └── total-execution-time.png
├── algorithms.py
├── app.py
├── benchmark.py
├── test_algorithms.py
├── requirements.txt
├── results.csv
├── .gitignore
└── README.md
```


## Limitations

- Patient data is entirely synthetic.
- Urgency levels are manually assigned.
- The simulation does not model clinical diagnoses.
- Continuous high-priority arrivals may cause starvation
  of lower-priority patients.
- Execution times depend on hardware and system workload.
- Patient records are stored temporarily in session memory.

## Future Improvements

- Dynamic patient priority updates.
- Priority aging to reduce starvation.
- Persistent database integration.
- Multiple treatment stations.
- Additional priority queue implementations.
- More extensive workload and memory analysis.

## Disclaimer

TriageFlow is an educational algorithm analysis project.
It is not a clinical decision-making system and must not
be used for real-world medical triage.

## Author

Tapiwa Karumekayi

Computer Science | Stetson University

CSCI 311: Algorithms Analysis | Fall 2026
