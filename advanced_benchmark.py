
import csv
import random
import statistics
import time
import tracemalloc
from dataclasses import asdict

from algorithms import (
    Patient,
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue,
)

from instrumented_algorithms import (
    InstrumentedUnsortedQueue,
    InstrumentedMaxHeap,
)


SIZES = [100, 500, 1000, 2000, 5000, 10000]

SCENARIOS = [
    "Random",
    "Ascending",
    "Descending",
    "Identical",
    "Critical Burst",
]

TRIALS = 5
PEEK_REPETITIONS = 100

ALGORITHMS = {
    "Unsorted List": (
        UnsortedPriorityQueue,
        InstrumentedUnsortedQueue,
    ),
    "Binary Max-Heap": (
        MaxHeapPriorityQueue,
        InstrumentedMaxHeap,
    ),
}


def generate_patients(n, scenario, seed=42):
    rng = random.Random(seed)

    urgencies = [
        rng.randint(1, 5)
        for _ in range(n)
    ]

    if scenario == "Ascending":
        urgencies.sort()

    elif scenario == "Descending":
        urgencies.sort(reverse=True)

    elif scenario == "Identical":
        urgencies = [3] * n

    elif scenario == "Critical Burst":
        urgencies = [
            5 if (i // 20) % 5 == 4
            else rng.randint(1, 3)
            for i in range(n)
        ]

    elif scenario != "Random":
        raise ValueError("Unknown scenario")

    return [
        Patient(
            patient_id=f"P{i + 1:05d}",
            name=f"Patient {i + 1}",
            urgency=urgency,
            arrival_order=i + 1,
        )
        for i, urgency in enumerate(urgencies)
    ]


def expected_order(patients):
    return sorted(
        patients,
        key=lambda p: p.priority,
        reverse=True,
    )


def measure_timing(Queue, patients):
    queue = Queue()

    start = time.perf_counter_ns()

    for patient in patients:
        queue.insert(patient)

    insertion_ms = (
        time.perf_counter_ns() - start
    ) / 1_000_000

    start = time.perf_counter_ns()

    for _ in range(PEEK_REPETITIONS):
        queue.peek()

    peek_us = (
        time.perf_counter_ns() - start
    ) / (PEEK_REPETITIONS * 1000)

    start = time.perf_counter_ns()

    for _ in range(len(patients)):
        queue.remove()

    removal_ms = (
        time.perf_counter_ns() - start
    ) / 1_000_000

    return {
        "insertion_ms": insertion_ms,
        "peek_us": peek_us,
        "removal_ms": removal_ms,
        "total_ms": insertion_ms + removal_ms,
    }


def measure_operations(Queue, patients):
    queue = Queue()
    expected = expected_order(patients)

    for patient in patients:
        queue.insert(patient)

    insertion = asdict(queue.counts)

    queue.reset_counts()

    assert queue.peek() == expected[0]
    assert queue.size() == len(patients)

    peek = asdict(queue.counts)

    queue.reset_counts()

    actual = []

    while not queue.is_empty():
        actual.append(queue.remove())

    removal = asdict(queue.counts)

    assert actual == expected, (
        "Incorrect treatment order"
    )

    assert queue.is_empty()

    return {
        "insertion_comparisons":
            insertion["comparisons"],
        "insertion_swaps":
            insertion["swaps"],
        "peek_comparisons":
            peek["comparisons"],
        "removal_comparisons":
            removal["comparisons"],
        "removal_swaps":
            removal["swaps"],
        "list_shifts":
            removal["list_shifts"],
        "elements_examined":
            removal["elements_examined"],
        "heapify_iterations":
            insertion["heapify_iterations"]
            + removal["heapify_iterations"],
        "total_comparisons":
            insertion["comparisons"]
            + removal["comparisons"],
    }


def measure_memory(Queue, patients):
    # Patients are allocated before tracing begins.
    # This isolates additional queue allocation.

    tracemalloc.start()

    try:
        queue = Queue()

        for patient in patients:
            queue.insert(patient)

        _, peak = tracemalloc.get_traced_memory()

    finally:
        tracemalloc.stop()

    return peak / 1024


def write_csv(filename, rows):
    if not rows:
        return

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys()),
        )

        writer.writeheader()
        writer.writerows(rows)


def run_benchmark():
    raw_results = []
    summary_results = []

    print("=" * 75)
    print("TRIAGEFLOW - ADVANCED ALGORITHM BENCHMARK")
    print("=" * 75)

    for scenario in SCENARIOS:
        for n in SIZES:

            measurements = {
                name: []
                for name in ALGORITHMS
            }

            for trial in range(TRIALS):

                patients = generate_patients(
                    n,
                    scenario,
                    seed=42 + trial,
                )

                names = list(ALGORITHMS)

                # Alternate execution order.
                if trial % 2:
                    names.reverse()

                for name in names:

                    Queue, InstrumentedQueue = (
                        ALGORITHMS[name]
                    )

                    timing = measure_timing(
                        Queue,
                        patients,
                    )

                    operations = measure_operations(
                        InstrumentedQueue,
                        patients,
                    )

                    memory = measure_memory(
                        Queue,
                        patients,
                    )

                    row = {
                        "scenario": scenario,
                        "patients": n,
                        "algorithm": name,
                        "trial": trial + 1,
                        **timing,
                        **operations,
                        "peak_memory_kib": memory,
                        "correctness": "PASS",
                    }

                    raw_results.append(row)
                    measurements[name].append(row)

            for name, rows in measurements.items():

                summary = {
                    "scenario": scenario,
                    "patients": n,
                    "algorithm": name,
                    "trials": TRIALS,
                }

                numeric_fields = [
                    key for key in rows[0]
                    if key not in [
                        "scenario",
                        "patients",
                        "algorithm",
                        "trial",
                        "correctness",
                    ]
                ]

                for field in numeric_fields:
                    values = [
                        row[field] for row in rows
                    ]

                    summary[field] = round(
                        statistics.median(values),
                        6,
                    )

                totals = [
                    row["total_ms"]
                    for row in rows
                ]

                summary["min_total_ms"] = round(
                    min(totals), 6
                )

                summary["max_total_ms"] = round(
                    max(totals), 6
                )

                summary["stdev_total_ms"] = round(
                    statistics.stdev(totals), 6
                )

                summary["correctness"] = "PASS"

                summary_results.append(summary)

                print(
                    f"{scenario:15} | "
                    f"{n:6} patients | "
                    f"{name:16} | "
                    f"{summary['total_ms']:10.4f} ms | "
                    f"{summary['total_comparisons']:12,.0f} "
                    f"comparisons"
                )

            # Save progress after each experiment.
            write_csv(
                "advanced_raw_results.csv",
                raw_results,
            )

            write_csv(
                "advanced_results.csv",
                summary_results,
            )

    print("\nBenchmark completed successfully!")
    print("Raw results: advanced_raw_results.csv")
    print("Summary: advanced_results.csv")
    print(f"Total trials: {len(raw_results)}")


if __name__ == "__main__":
    run_benchmark()
