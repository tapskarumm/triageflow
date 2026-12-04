
from dataclasses import dataclass

from algorithms import (
    Patient,
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue,
)


@dataclass
class OperationCounts:
    comparisons: int = 0
    swaps: int = 0
    elements_examined: int = 0
    heapify_iterations: int = 0
    list_shifts: int = 0
    insertions: int = 0
    peeks: int = 0
    removals: int = 0


class InstrumentedUnsortedQueue(UnsortedPriorityQueue):

    def __init__(self):
        super().__init__()
        self.counts = OperationCounts()

    def reset_counts(self):
        self.counts = OperationCounts()

    def insert(self, patient):
        self.counts.insertions += 1
        super().insert(patient)

    def _highest_priority_index(self):
        if not self.patients:
            return None

        highest = 0
        self.counts.elements_examined += 1

        for i in range(1, len(self.patients)):
            self.counts.comparisons += 1
            self.counts.elements_examined += 1

            if self.patients[i].priority > self.patients[highest].priority:
                highest = i

        return highest

    def peek(self):
        self.counts.peeks += 1
        return super().peek()

    def remove(self):
        self.counts.removals += 1

        index = self._highest_priority_index()

        if index is None:
            return None

        # Number of references shifted by removing
        # an element from the Python list.
        self.counts.list_shifts += (
            len(self.patients) - index - 1
        )

        return self.patients.pop(index)


class InstrumentedMaxHeap(MaxHeapPriorityQueue):

    def __init__(self):
        super().__init__()
        self.counts = OperationCounts()

    def reset_counts(self):
        self.counts = OperationCounts()

    def insert(self, patient):
        self.counts.insertions += 1
        super().insert(patient)

    def peek(self):
        self.counts.peeks += 1
        return super().peek()

    def remove(self):
        self.counts.removals += 1
        return super().remove()

    def _heapify_up(self, index):
        while index > 0:
            self.counts.heapify_iterations += 1

            parent = (index - 1) // 2

            self.counts.comparisons += 1

            if self.patients[index].priority <= self.patients[parent].priority:
                break

            self.patients[index], self.patients[parent] = (
                self.patients[parent],
                self.patients[index]
            )

            self.counts.swaps += 1
            index = parent

    def _heapify_down(self, index):
        size = len(self.patients)

        while True:
            self.counts.heapify_iterations += 1

            largest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size:
                self.counts.comparisons += 1

                if self.patients[left].priority > self.patients[largest].priority:
                    largest = left

            if right < size:
                self.counts.comparisons += 1

                if self.patients[right].priority > self.patients[largest].priority:
                    largest = right

            if largest == index:
                break

            self.patients[index], self.patients[largest] = (
                self.patients[largest],
                self.patients[index]
            )

            self.counts.swaps += 1
            index = largest
