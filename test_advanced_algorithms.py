
import random
import unittest

from algorithms import (
    Patient,
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue,
)

from instrumented_algorithms import (
    InstrumentedUnsortedQueue,
    InstrumentedMaxHeap,
)

from advanced_benchmark import (
    generate_patients,
    SCENARIOS,
)


QUEUES = [
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue,
    InstrumentedUnsortedQueue,
    InstrumentedMaxHeap,
]


class TestAdvancedAlgorithms(unittest.TestCase):

    def test_all_input_scenarios(self):
        for scenario in SCENARIOS:
            for Queue in QUEUES:
                with self.subTest(
                    scenario=scenario,
                    algorithm=Queue.__name__,
                ):
                    patients = generate_patients(
                        500, scenario
                    )

                    expected = sorted(
                        patients,
                        key=lambda p: p.priority,
                        reverse=True,
                    )

                    queue = Queue()

                    for patient in patients:
                        queue.insert(patient)

                    actual = [
                        queue.remove()
                        for _ in patients
                    ]

                    self.assertEqual(actual, expected)
                    self.assertTrue(queue.is_empty())

    def test_empty_operations(self):
        for Queue in QUEUES:
            queue = Queue()

            self.assertIsNone(queue.peek())
            self.assertIsNone(queue.remove())
            self.assertEqual(queue.size(), 0)

    def test_fifo_with_identical_urgency(self):
        for Queue in QUEUES:
            queue = Queue()

            patients = generate_patients(
                200, "Identical"
            )

            for patient in patients:
                queue.insert(patient)

            actual = [
                queue.remove()
                for _ in patients
            ]

            self.assertEqual(actual, patients)

    def test_interleaved_operations(self):
        for Queue in QUEUES:
            rng = random.Random(42)
            queue = Queue()
            reference = []

            for i in range(1000):

                if not reference or rng.random() < 0.65:

                    patient = Patient(
                        f"P{i}",
                        f"Patient {i}",
                        rng.randint(1, 5),
                        i,
                    )

                    queue.insert(patient)
                    reference.append(patient)

                else:
                    expected = max(
                        reference,
                        key=lambda p: p.priority,
                    )

                    self.assertEqual(
                        queue.remove(), expected
                    )

                    reference.remove(expected)

                self.assertEqual(
                    queue.size(), len(reference)
                )

                expected = (
                    max(
                        reference,
                        key=lambda p: p.priority,
                    )
                    if reference else None
                )

                self.assertEqual(
                    queue.peek(), expected
                )

            while reference:
                expected = max(
                    reference,
                    key=lambda p: p.priority,
                )

                self.assertEqual(
                    queue.remove(), expected
                )

                reference.remove(expected)

            self.assertTrue(queue.is_empty())

    def test_heap_invariant(self):
        for Queue in [
            MaxHeapPriorityQueue,
            InstrumentedMaxHeap,
        ]:
            queue = Queue()

            def verify_heap():
                for i in range(
                    1, len(queue.patients)
                ):
                    parent = (i - 1) // 2

                    self.assertGreaterEqual(
                        queue.patients[parent].priority,
                        queue.patients[i].priority,
                    )

            for patient in generate_patients(
                500, "Random"
            ):
                queue.insert(patient)
                verify_heap()

            while not queue.is_empty():
                queue.remove()
                verify_heap()

    def test_exact_list_comparisons(self):
        for n in [10, 100, 500]:
            queue = InstrumentedUnsortedQueue()

            for patient in generate_patients(
                n, "Random"
            ):
                queue.insert(patient)

            queue.reset_counts()

            while not queue.is_empty():
                queue.remove()

            self.assertEqual(
                queue.counts.comparisons,
                n * (n - 1) // 2,
            )

    def test_peek_comparison_counts(self):
        patients = generate_patients(
            100, "Random"
        )

        for Queue, expected in [
            (InstrumentedUnsortedQueue, 99),
            (InstrumentedMaxHeap, 0),
        ]:
            queue = Queue()

            for patient in patients:
                queue.insert(patient)

            queue.reset_counts()
            queue.peek()

            self.assertEqual(
                queue.counts.comparisons,
                expected,
            )

            self.assertEqual(queue.size(), 100)

    def test_counter_reset(self):
        for Queue in [
            InstrumentedUnsortedQueue,
            InstrumentedMaxHeap,
        ]:
            queue = Queue()

            for patient in generate_patients(
                100, "Random"
            ):
                queue.insert(patient)

            queue.peek()
            queue.reset_counts()

            for value in vars(queue.counts).values():
                self.assertEqual(value, 0)

            self.assertEqual(queue.size(), 100)


if __name__ == "__main__":
    unittest.main()
