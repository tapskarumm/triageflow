
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import math
import random
from pathlib import Path

from algorithms import (
    Patient,
    UnsortedPriorityQueue,
    MaxHeapPriorityQueue
)

from benchmark import run_benchmark
from advanced_dashboard import render_advanced_dashboard


# Application configuration
st.set_page_config(
    page_title="TriageFlow",
    page_icon="🏥",
    layout="wide"
)

# Custom dashboard styling
st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    background-color: #F1F5F9;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    color: #0F766E;
    font-weight: 700;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #E2E8F0;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}

h1, h2, h3 {
    letter-spacing: -0.5px;
}

</style>
""", unsafe_allow_html=True)


URGENCY_LABELS = {
    1: "Routine",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Critical"
}

URGENCY_COLORS = {
    1: "#64748b",
    2: "#22c55e",
    3: "#eab308",
    4: "#f97316",
    5: "#ef4444"
}


# Keep the queues active when Streamlit refreshes.
if "heap" not in st.session_state:
    st.session_state.heap = MaxHeapPriorityQueue()

if "list_queue" not in st.session_state:
    st.session_state.list_queue = UnsortedPriorityQueue()

if "arrival" not in st.session_state:
    st.session_state.arrival = 0

if "processed" not in st.session_state:
    st.session_state.processed = []

if "last_processed" not in st.session_state:
    st.session_state.last_processed = None


# Add the same patient to both algorithms.
def add_patient(name, urgency):
    st.session_state.arrival += 1

    arrival = st.session_state.arrival

    patient = Patient(
        patient_id=f"P{arrival:04d}",
        name=name,
        urgency=urgency,
        arrival_order=arrival
    )

    st.session_state.heap.insert(patient)
    st.session_state.list_queue.insert(patient)

    return patient


# Process the next patient using both algorithms.
def process_patient():
    heap_patient = st.session_state.heap.remove()
    list_patient = st.session_state.list_queue.remove()

    # Both algorithms should return the same patient.
    if heap_patient != list_patient:
        st.error("Algorithm mismatch detected.")
        return

    if heap_patient is not None:
        st.session_state.processed.append(heap_patient)
        st.session_state.last_processed = heap_patient


# Convert patient objects into a readable table.
def patient_table(patients):
    return pd.DataFrame(
        [
            {
                "Patient ID": p.patient_id,
                "Patient Name": p.name,
                "Urgency": p.urgency,
                "Classification": URGENCY_LABELS[p.urgency],
                "Arrival Order": p.arrival_order
            }
            for p in patients
        ]
    )


# Reset the simulation.
def reset_system():
    st.session_state.heap = MaxHeapPriorityQueue()
    st.session_state.list_queue = UnsortedPriorityQueue()
    st.session_state.arrival = 0
    st.session_state.processed = []
    st.session_state.last_processed = None


# Draw the actual binary heap.
def draw_heap(patients):
    fig, ax = plt.subplots(figsize=(12, 5))

    if not patients:
        ax.text(
            0.5, 0.5,
            "The heap is empty",
            ha="center",
            va="center",
            fontsize=16
        )
        ax.axis("off")
        return fig

    positions = {}

    for i in range(len(patients)):
        level = int(math.log2(i + 1))
        first_index = 2 ** level - 1
        position = i - first_index

        x = (position + 0.5) / (2 ** level)
        y = -level

        positions[i] = (x, y)

    # Connect every child to its parent.
    for i in range(1, len(patients)):
        parent = (i - 1) // 2

        x1, y1 = positions[parent]
        x2, y2 = positions[i]

        ax.plot(
            [x1, x2],
            [y1, y2],
            color="#94a3b8",
            linewidth=1.8,
            zorder=1
        )

    # Display patient nodes.
    for i, patient in enumerate(patients):
        x, y = positions[i]

        ax.scatter(
            x,
            y,
            s=1600,
            color=URGENCY_COLORS[patient.urgency],
            edgecolors="white",
            linewidths=2,
            zorder=2
        )

        ax.text(
            x,
            y,
            f"{patient.patient_id}\nU{patient.urgency}",
            ha="center",
            va="center",
            color="white",
            fontsize=9,
            fontweight="bold",
            zorder=3
        )

    ax.set_title(
        "Binary Max-Heap Structure",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlim(-0.05, 1.05)
    ax.margins(y=0.25)
    ax.axis("off")

    fig.tight_layout()

    return fig


# Sidebar navigation
st.sidebar.title("🏥 TriageFlow")

st.sidebar.caption(
    "Algorithm Analysis Project"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Patient Management",
        "Algorithm Visualizer",
        "Performance Lab",
        "Advanced Analytics"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### Urgency Levels")

for level in range(5, 0, -1):
    st.sidebar.markdown(
        f":{['gray', 'green', 'orange', 'orange', 'red'][level - 1]}"
        f"[**{level} — {URGENCY_LABELS[level]}**]"
    )

st.sidebar.divider()

if st.sidebar.button(
    "Reset Simulation",
    use_container_width=True
):
    reset_system()
    st.rerun()

st.sidebar.caption(
    "Educational simulation only. "
    "Not intended for clinical use."
)


# PAGE 1: PATIENT MANAGEMENT

if page == "Patient Management":

    st.title("🏥 TriageFlow")
    st.caption(
        "Emergency Department Patient Prioritization System"
    )

    waiting = st.session_state.heap.patients

    critical = sum(
        p.urgency == 5 for p in waiting
    )

    next_patient = st.session_state.heap.peek()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Patients Waiting",
        len(waiting)
    )

    c2.metric(
        "Critical Patients",
        critical
    )

    c3.metric(
        "Patients Processed",
        len(st.session_state.processed)
    )

    c4.metric(
        "Total Registrations",
        st.session_state.arrival
    )

    st.divider()

    left, right = st.columns([1, 2])

    with left:
        st.subheader("Register Patient")

        with st.form(
            "registration",
            clear_on_submit=True
        ):
            name = st.text_input(
                "Simulated Patient Name"
            )

            urgency = st.selectbox(
                "Urgency Level",
                options=[1, 2, 3, 4, 5],
                index=2,
                format_func=lambda x:
                    f"{x} - {URGENCY_LABELS[x]}"
            )

            submitted = st.form_submit_button(
                "Add Patient",
                use_container_width=True
            )

        if submitted:
            if not name.strip():
                st.warning("Enter a patient name.")
            else:
                add_patient(name.strip(), urgency)
                st.rerun()

        st.divider()

        st.subheader("Simulation Tools")

        if st.button(
            "Generate 10 Random Patients",
            use_container_width=True
        ):
            for i in range(10):
                add_patient(
                    f"Patient {st.session_state.arrival + 1}",
                    random.randint(1, 5)
                )

            st.rerun()

        if st.button(
            "Load Demo Scenario",
            use_container_width=True
        ):
            demo_patients = [
                ("Patient A", 2),
                ("Patient B", 5),
                ("Patient C", 3),
                ("Patient D", 5),
                ("Patient E", 1),
                ("Patient F", 4)
            ]

            for name, urgency in demo_patients:
                add_patient(name, urgency)

            st.rerun()

    with right:

        st.subheader("Next Patient")

        if next_patient is not None:
            message = (
                f"{next_patient.patient_id} — "
                f"{next_patient.name} | "
                f"Urgency {next_patient.urgency} "
                f"({URGENCY_LABELS[next_patient.urgency]})"
            )

            if next_patient.urgency == 5:
                st.error(message)
            elif next_patient.urgency == 4:
                st.warning(message)
            else:
                st.info(message)

            if st.button(
                "Process Next Patient",
                type="primary",
                use_container_width=True
            ):
                process_patient()
                st.rerun()

        else:
            st.info("No patients currently waiting.")

        if st.session_state.last_processed:
            last = st.session_state.last_processed

            st.success(
                f"Last processed: {last.patient_id} "
                f"— {last.name}"
            )

        st.subheader("Waiting Queue")

        # Sorting is only for displaying the queue.
        # Actual processing uses our priority queues.
        ordered = sorted(
            waiting,
            key=lambda p: p.priority,
            reverse=True
        )

        if ordered:
            st.dataframe(
                patient_table(ordered),
                hide_index=True,
                use_container_width=True
            )
        else:
            st.caption("The waiting queue is empty.")

    st.divider()

    st.subheader("Processed Patient History")

    if st.session_state.processed:
        st.dataframe(
            patient_table(st.session_state.processed),
            hide_index=True,
            use_container_width=True
        )
    else:
        st.caption("No patients have been processed.")


# PAGE 2: ALGORITHM VISUALIZER

elif page == "Algorithm Visualizer":

    st.title("Algorithm Visualizer")

    st.caption(
        "Explore how the two priority queues "
        "store and prioritize identical patients."
    )

    heap_patients = st.session_state.heap.patients
    list_patients = st.session_state.list_queue.patients

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Binary Max-Heap")

        st.markdown(
            "**Insertion:** O(log n) amortized upper bound  \n"
            "**Peek:** O(1)  \n"
            "**Removal:** O(log n) amortized upper bound"
        )

        if heap_patients:
            if len(heap_patients) > 15:
                st.info(
                    "Showing the first 15 heap nodes "
                    "for readability."
                )

            fig = draw_heap(heap_patients[:15])

            st.pyplot(fig)
            plt.close(fig)

            st.markdown("**Internal Heap Array**")

            st.dataframe(
                patient_table(heap_patients),
                hide_index=True,
                use_container_width=True
            )

        else:
            st.info(
                "Register patients on the "
                "Patient Management page first."
            )

    with c2:
        st.subheader("Unsorted List")

        st.markdown(
            "**Insertion:** O(1) amortized  \n"
            "**Peek:** O(n)  \n"
            "**Removal:** O(n)"
        )

        if list_patients:
            st.markdown("**Internal List Order**")

            st.dataframe(
                patient_table(list_patients),
                hide_index=True,
                use_container_width=True
            )

            st.caption(
                "The unsorted list searches all waiting "
                "patients to locate the highest priority."
            )
        else:
            st.info("The list is empty.")

    st.divider()

    st.subheader("Algorithm Agreement")

    heap_next = st.session_state.heap.peek()
    list_next = st.session_state.list_queue.peek()

    if heap_next == list_next:
        st.success(
            "Both algorithms agree on the next patient."
        )
    else:
        st.error("Algorithm mismatch detected.")

    if heap_next:
        st.write(
            f"Next patient: **{heap_next.name}** "
            f"(Urgency {heap_next.urgency})"
        )

    st.subheader("Heap Property")

    valid_heap = all(
        heap_patients[(i - 1) // 2].priority
        >= heap_patients[i].priority
        for i in range(1, len(heap_patients))
    )

    if valid_heap:
        st.success(
            "Heap invariant satisfied: every parent "
            "has priority greater than or equal to "
            "its children."
        )
    else:
        st.error("Heap invariant violated.")


# PAGE 3: PERFORMANCE LAB

elif page == "Performance Lab":

    st.title("Performance Lab")

    st.caption(
        "Experimental comparison of the unsorted list "
        "and binary max-heap priority queues."
    )

    st.subheader("Saved Experimental Results")

    results_path = Path(__file__).with_name("results.csv")

    if results_path.exists():

        results = pd.read_csv(results_path)

        largest = results.loc[
            results["patients"].idxmax()
        ]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Largest Dataset",
            f"{int(largest['patients']):,}"
        )

        c2.metric(
            "Speedup at Largest Dataset",
            f"{largest['speedup']:.2f}x"
        )

        reduction = (
            1 - largest["heap_total_ms"]
            / largest["list_total_ms"]
        ) * 100

        c3.metric(
            "Runtime Reduction",
            f"{reduction:.2f}%"
        )

        st.subheader("Total Execution Time")

        chart_data = results.set_index("patients")[
            ["list_total_ms", "heap_total_ms"]
        ].rename(
            columns={
                "list_total_ms": "Unsorted List",
                "heap_total_ms": "Binary Max-Heap"
            }
        )

        st.line_chart(chart_data)

        left, right = st.columns(2)

        with left:
            st.subheader("Insertion Time (ms)")

            st.line_chart(
                results.set_index("patients")[
                    [
                        "list_insertion_ms",
                        "heap_insertion_ms"
                    ]
                ].rename(
                    columns={
                        "list_insertion_ms": "Unsorted List",
                        "heap_insertion_ms": "Binary Max-Heap"
                    }
                )
            )

        with right:
            st.subheader("Removal Time (ms)")

            st.line_chart(
                results.set_index("patients")[
                    [
                        "list_removal_ms",
                        "heap_removal_ms"
                    ]
                ].rename(
                    columns={
                        "list_removal_ms": "Unsorted List",
                        "heap_removal_ms": "Binary Max-Heap"
                    }
                )
            )

        st.subheader("Speedup by Population Size")

        st.bar_chart(
            results.set_index("patients")["speedup"]
        )

        st.subheader("Experimental Data")

        st.dataframe(
            results,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Download Experimental Results",
            data=results.to_csv(index=False),
            file_name="triageflow_results.csv",
            mime="text/csv"
        )

    else:
        st.warning(
            "No saved benchmark results found. "
            "Run python benchmark.py first."
        )

    st.divider()

    st.subheader("Run a Live Experiment")

    population = st.slider(
        "Number of Simulated Patients",
        min_value=100,
        max_value=5000,
        value=1000,
        step=100
    )

    trials = st.selectbox(
        "Number of Trials",
        [1, 3, 5],
        index=1
    )

    if st.button(
        "Run Performance Benchmark",
        type="primary"
    ):
        with st.spinner("Running both algorithms..."):

            live_results = run_benchmark(
                sizes=[population],
                trials=trials
            )

            st.session_state.live_results = live_results

    if "live_results" in st.session_state:

        result = st.session_state.live_results[0]

        st.caption(
            f"Latest experiment: "
            f"{result['patients']:,} patients"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Unsorted List",
            f"{result['list_total_ms']:.4f} ms"
        )

        c2.metric(
            "Binary Max-Heap",
            f"{result['heap_total_ms']:.4f} ms"
        )

        c3.metric(
            "Heap Speedup",
            f"{result['speedup']:.2f}x"
        )

        comparison = pd.DataFrame({
            "Algorithm": [
                "Unsorted List",
                "Binary Max-Heap"
            ],
            "Runtime (ms)": [
                result["list_total_ms"],
                result["heap_total_ms"]
            ]
        })

        st.bar_chart(
            comparison.set_index("Algorithm")
        )

    st.divider()

    st.subheader("Theoretical Complexity")

    complexity = pd.DataFrame({
        "Operation": [
            "Insertion",
            "Peek",
            "Removal",
            "Full Workload",
            "Storage"
        ],
        "Unsorted List": [
            "O(1) amortized",
            "O(n)",
            "O(n)",
            "O(n²)",
            "O(n)"
        ],
        "Binary Max-Heap": [
            "O(log n) amortized",
            "O(1)",
            "O(log n) amortized",
            "O(n log n)",
            "O(n)"
        ]
    })

    st.dataframe(
        complexity,
        hide_index=True,
        use_container_width=True
    )


# PAGE 4: ADVANCED ANALYTICS

elif page == "Advanced Analytics":

    render_advanced_dashboard()


st.divider()

st.caption(
    "TriageFlow | CSCI 311: Algorithms Analysis | "
    "Educational Patient Prioritization Simulation"
)
