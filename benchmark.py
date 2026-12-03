
import random
import time
import statistics
import csv

from algorithms import (
    Patient,
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue
)


# Generate simulated patients for our experiments.
def generate_patients(n, seed=42):
    rng = random.Random(seed)

    return [
        Patient(
            patient_id=f"P{i:05d}",
            name=f"Patient {i}",
            urgency=rng.randint(1, 5),
            arrival_order=i
        )
        for i in range(n)
    ]


# Measure insertion and removal separately.
def measure_performance(algorithm, patients):
    queue = algorithm()

    start = time.perf_counter()

    for patient in patients:
        queue.insert(patient)

    insertion_time = time.perf_counter() - start

    start = time.perf_counter()

    while not queue.is_empty():
        queue.remove()

    removal_time = time.perf_counter() - start

    return (
        insertion_time * 1000,
        removal_time * 1000
    )


# Compare both algorithms using the same patient populations.
def run_benchmark(
    sizes=(100, 500, 1000, 2000, 5000, 10000),
    trials=5
):
    results = []

    for n in sizes:
        list_insertions = []
        list_removals = []
        list_totals = []

        heap_insertions = []
        heap_removals = []
        heap_totals = []

        for trial in range(trials):
            patients = generate_patients(n, seed=42 + trial)

            # Alternate execution order to reduce timing bias.
            if trial % 2 == 0:
                list_times = measure_performance(
                    UnsortedPriorityQueue, patients
                )
                heap_times = measure_performance(
                    MaxHeapPriorityQueue, patients
                )
            else:
                heap_times = measure_performance(
                    MaxHeapPriorityQueue, patients
                )
                list_times = measure_performance(
                    UnsortedPriorityQueue, patients
                )

            list_insertions.append(list_times[0])
            list_removals.append(list_times[1])
            list_totals.append(sum(list_times))

            heap_insertions.append(heap_times[0])
            heap_removals.append(heap_times[1])
            heap_totals.append(sum(heap_times))

        list_insert = statistics.median(list_insertions)
        list_remove = statistics.median(list_removals)

        heap_insert = statistics.median(heap_insertions)
        heap_remove = statistics.median(heap_removals)

        list_total = statistics.median(list_totals)
        heap_total = statistics.median(heap_totals)

        speedup = list_total / heap_total if heap_total > 0 else 0

        results.append({
            "patients": n,
            "list_insertion_ms": round(list_insert, 6),
            "list_removal_ms": round(list_remove, 6),
            "list_total_ms": round(list_total, 6),
            "heap_insertion_ms": round(heap_insert, 6),
            "heap_removal_ms": round(heap_remove, 6),
            "heap_total_ms": round(heap_total, 6),
            "speedup": round(speedup, 2)
        })

        print(
            f"Patients: {n:>6} | "
            f"List: {list_total:>10.4f} ms | "
            f"Heap: {heap_total:>10.4f} ms | "
            f"Speedup: {speedup:.2f}x"
        )

    return results


# Save our experimental results for the technical report.
def save_results(results, filename="results.csv"):
    if not results:
        return

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to {filename}")


if __name__ == "__main__":
    print("=" * 75)
    print("TRIAGEFLOW - ALGORITHM PERFORMANCE BENCHMARK")
    print("=" * 75)

    results = run_benchmark()
    save_results(results)

    print("\nBenchmark completed successfully!")
