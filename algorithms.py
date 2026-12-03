
from dataclasses import dataclass


@dataclass
class Patient:
    patient_id: str
    name: str
    urgency: int
    arrival_order: int

    @property
    def priority(self):
        # Higher urgency comes first.
        # If urgency is equal, the earlier patient comes first.
        return (self.urgency, -self.arrival_order)


# ALGORITHM 1: UNSORTED LIST

class UnsortedPriorityQueue:

    def __init__(self):
        self.patients = []

    def insert(self, patient):
        # Adding to the end of a list is O(1) amortized.
        self.patients.append(patient)

    def _highest_priority_index(self):
        if not self.patients:
            return None

        highest = 0

        # Search through the entire list to find the next patient.
        for i in range(1, len(self.patients)):
            if self.patients[i].priority > self.patients[highest].priority:
                highest = i

        return highest

    def peek(self):
        index = self._highest_priority_index()

        if index is None:
            return None

        return self.patients[index]

    def remove(self):
        index = self._highest_priority_index()

        if index is None:
            return None

        return self.patients.pop(index)

    def is_empty(self):
        return len(self.patients) == 0

    def size(self):
        return len(self.patients)


# ALGORITHM 2: BINARY MAX-HEAP

class MaxHeapPriorityQueue:

    def __init__(self):
        self.patients = []

    def insert(self, patient):
        self.patients.append(patient)

        # Restore the heap property after adding a patient.
        self._heapify_up(len(self.patients) - 1)

    def _heapify_up(self, index):
        while index > 0:
            parent = (index - 1) // 2

            if self.patients[index].priority <= self.patients[parent].priority:
                break

            # Swap the patient with their parent.
            self.patients[index], self.patients[parent] = (
                self.patients[parent],
                self.patients[index]
            )

            index = parent

    def peek(self):
        # The highest-priority patient is always at the root.
        if not self.patients:
            return None

        return self.patients[0]

    def remove(self):
        if not self.patients:
            return None

        if len(self.patients) == 1:
            return self.patients.pop()

        highest = self.patients[0]

        # Move the last patient to the root.
        self.patients[0] = self.patients.pop()

        # Restore the heap property after removal.
        self._heapify_down(0)

        return highest

    def _heapify_down(self, index):
        size = len(self.patients)

        while True:
            largest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size:
                if self.patients[left].priority > self.patients[largest].priority:
                    largest = left

            if right < size:
                if self.patients[right].priority > self.patients[largest].priority:
                    largest = right

            # Stop once the heap property is restored.
            if largest == index:
                break

            self.patients[index], self.patients[largest] = (
                self.patients[largest],
                self.patients[index]
            )

            index = largest

    def is_empty(self):
        return len(self.patients) == 0

    def size(self):
        return len(self.patients)
