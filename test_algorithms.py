
import unittest
import random

from algorithms import (
    Patient,
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue
)


class TestPriorityQueues(unittest.TestCase):

    def setUp(self):
        # Run the same tests on both implementations.
        self.algorithms = [
            UnsortedPriorityQueue,
            MaxHeapPriorityQueue
        ]

    def test_empty_queue(self):
        for algorithm in self.algorithms:
            queue = algorithm()

            self.assertTrue(queue.is_empty())
            self.assertEqual(queue.size(), 0)
            self.assertIsNone(queue.peek())
            self.assertIsNone(queue.remove())

    def test_single_patient(self):
        for algorithm in self.algorithms:
            queue = algorithm()
            patient = Patient("P001", "Alex", 3, 1)

            queue.insert(patient)

            self.assertEqual(queue.size(), 1)
            self.assertEqual(queue.peek(), patient)
            self.assertEqual(queue.remove(), patient)
            self.assertTrue(queue.is_empty())

    def test_highest_priority(self):
        for algorithm in self.algorithms:
            queue = algorithm()

            queue.insert(Patient("P001", "Alex", 2, 1))
            queue.insert(Patient("P002", "Sam", 5, 2))
            queue.insert(Patient("P003", "Jordan", 3, 3))

            self.assertEqual(queue.remove().name, "Sam")
            self.assertEqual(queue.remove().name, "Jordan")
            self.assertEqual(queue.remove().name, "Alex")

    def test_equal_priority(self):
        for algorithm in self.algorithms:
            queue = algorithm()

            # Patients with equal urgency should follow arrival order.
            queue.insert(Patient("P001", "Alex", 5, 1))
            queue.insert(Patient("P002", "Sam", 5, 2))
            queue.insert(Patient("P003", "Jordan", 5, 3))

            self.assertEqual(queue.remove().name, "Alex")
            self.assertEqual(queue.remove().name, "Sam")
            self.assertEqual(queue.remove().name, "Jordan")

    def test_peek_does_not_remove(self):
        for algorithm in self.algorithms:
            queue = algorithm()
            queue.insert(Patient("P001", "Alex", 4, 1))

            queue.peek()

            self.assertEqual(queue.size(), 1)

    def test_new_critical_patient(self):
        for algorithm in self.algorithms:
            queue = algorithm()

            queue.insert(Patient("P001", "Alex", 2, 1))
            queue.insert(Patient("P002", "Sam", 3, 2))

            queue.remove()

            # A critical patient arrives while others are waiting.
            queue.insert(Patient("P003", "Jordan", 5, 3))

            self.assertEqual(queue.remove().name, "Jordan")
            self.assertEqual(queue.remove().name, "Alex")

    def test_large_random_population(self):
        rng = random.Random(42)

        patients = [
            Patient(
                f"P{i:04d}",
                f"Patient {i}",
                rng.randint(1, 5),
                i
            )
            for i in range(1000)
        ]

        # Use Python sorting as an independent reference.
        expected = sorted(
            patients,
            key=lambda patient: patient.priority,
            reverse=True
        )

        for algorithm in self.algorithms:
            queue = algorithm()

            for patient in patients:
                queue.insert(patient)

            actual = []

            while not queue.is_empty():
                actual.append(queue.remove())

            self.assertEqual(actual, expected)

    def test_heap_property(self):
        queue = MaxHeapPriorityQueue()
        rng = random.Random(42)

        def check_heap():
            for i in range(1, queue.size()):
                parent = (i - 1) // 2

                self.assertGreaterEqual(
                    queue.patients[parent].priority,
                    queue.patients[i].priority
                )

        # Check the heap after every insertion.
        for i in range(100):
            queue.insert(
                Patient(
                    f"P{i}",
                    f"Patient {i}",
                    rng.randint(1, 5),
                    i
                )
            )
            check_heap()

        # Check the heap after every removal.
        while not queue.is_empty():
            queue.remove()
            check_heap()


if __name__ == "__main__":
    unittest.main(verbosity=2)
