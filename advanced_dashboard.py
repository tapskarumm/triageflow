
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import math

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

COLORS = {
    "Unsorted List": "#64748B",
    "Binary Max-Heap": "#0F766E",
}


def comparison_chart(data, metric, ylabel, log=False):
    fig, ax = plt.subplots(figsize=(9, 4))

    for algorithm, group in data.groupby("algorithm"):
        group = group.sort_values("patients")

        ax.plot(
            group["patients"],
            group[metric],
            marker="o",
            linewidth=2,
            label=algorithm,
            color=COLORS[algorithm],
        )

    if log:
        ax.set_xscale("log")
        ax.set_yscale("log")

    ax.set_xlabel("Number of Patients")
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.2)
    ax.legend()

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


def render_advanced_dashboard():

    st.title("Advanced Analytics")

    st.caption(
        "Experimental evaluation of algorithm scalability, "
        "operation counts, memory allocation and runtime variability."
    )

    summary_path = BASE_DIR / "advanced_results.csv"
    raw_path = BASE_DIR / "advanced_raw_results.csv"

    if not summary_path.exists() or not raw_path.exists():
        st.warning(
            "Advanced benchmark results not found. "
            "Run python advanced_benchmark.py first."
        )
        return

    results = pd.read_csv(summary_path)
    raw = pd.read_csv(raw_path)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Algorithm Trials", len(raw))

    c2.metric(
        "Input Scenarios",
        results["scenario"].nunique()
    )

    c3.metric(
        "Largest Population",
        f"{results['patients'].max():,}"
    )

    pass_rate = (
        raw["correctness"].eq("PASS").mean() * 100
    )

    c4.metric(
        "Correctness Pass Rate",
        f"{pass_rate:.0f}%"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        scenario = st.selectbox(
            "Input Distribution",
            results["scenario"].unique(),
        )

    filtered = results[
        results["scenario"] == scenario
    ].copy()

    with right:
        sizes = sorted(
            filtered["patients"].unique()
        )

        population = st.selectbox(
            "Population Size",
            sizes,
            index=len(sizes) - 1,
        )

    descriptions = {
        "Random":
            "Uniformly generated urgency levels from 1 to 5.",
        "Ascending":
            "Urgency levels arranged in increasing order.",
        "Descending":
            "Urgency levels arranged in decreasing order.",
        "Identical":
            "Every patient has urgency 3, testing FIFO tie-breaking.",
        "Critical Burst":
            "Clusters of critical patients among lower-urgency arrivals.",
    }

    st.info(descriptions[scenario])

    selected = filtered[
        filtered["patients"] == population
    ].set_index("algorithm")

    list_row = selected.loc["Unsorted List"]
    heap_row = selected.loc["Binary Max-Heap"]

    speedup = (
        list_row["total_ms"] / heap_row["total_ms"]
    )

    runtime_reduction = (
        1 - heap_row["total_ms"] / list_row["total_ms"]
    ) * 100

    comparison_reduction = (
        1 - heap_row["total_comparisons"]
        / list_row["total_comparisons"]
    ) * 100

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Heap Speedup",
        f"{speedup:.2f}x"
    )

    c2.metric(
        "Runtime Reduction",
        f"{runtime_reduction:.2f}%"
    )

    c3.metric(
        "Fewer Priority Comparisons",
        f"{comparison_reduction:.2f}%"
    )

    st.divider()

    tabs = st.tabs([
        "Runtime",
        "Operation Counts",
        "Peek Performance",
        "Memory",
        "Variability",
        "Theory vs Experiment",
        "Experimental Data",
    ])

    # TAB 1: RUNTIME

    with tabs[0]:

        st.subheader("Algorithm Scalability")

        log_scale = st.checkbox(
            "Use logarithmic axes",
            value=True,
            key="runtime_log",
        )

        comparison_chart(
            filtered,
            "total_ms",
            "Total Runtime (ms)",
            log=log_scale,
        )

        st.caption(
            "Total runtime includes insertion and removal. "
            "Peek is measured separately."
        )

        left, right = st.columns(2)

        with left:
            st.subheader("Insertion Time")

            comparison_chart(
                filtered,
                "insertion_ms",
                "Insertion Time (ms)",
            )

        with right:
            st.subheader("Removal Time")

            comparison_chart(
                filtered,
                "removal_ms",
                "Removal Time (ms)",
            )

        st.subheader("Speedup by Population")

        runtime = filtered.pivot(
            index="patients",
            columns="algorithm",
            values="total_ms",
        )

        speedups = (
            runtime["Unsorted List"]
            / runtime["Binary Max-Heap"]
        )

        st.bar_chart(
            speedups.rename("Heap Speedup")
        )

        st.subheader("Performance Across All Scenarios")

        all_scenarios = results[
            results["patients"] == population
        ].pivot(
            index="scenario",
            columns="algorithm",
            values="total_ms",
        )

        all_scenarios["Speedup"] = (
            all_scenarios["Unsorted List"]
            / all_scenarios["Binary Max-Heap"]
        )

        st.dataframe(
            all_scenarios.round(4),
            width="stretch",
        )

    # TAB 2: OPERATION COUNTS

    with tabs[1]:

        st.subheader("Priority Comparison Counts")

        c1, c2 = st.columns(2)

        c1.metric(
            "Unsorted List",
            f"{list_row['total_comparisons']:,.0f}"
        )

        c2.metric(
            "Binary Max-Heap",
            f"{heap_row['total_comparisons']:,.0f}"
        )

        comparison_chart(
            filtered,
            "total_comparisons",
            "Priority Comparisons",
            log=True,
        )

        st.subheader("Operation Breakdown")

        operation_columns = {
            "insertion_comparisons":
                "Insertion Comparisons",
            "removal_comparisons":
                "Removal Comparisons",
            "peek_comparisons":
                "Peek Comparisons",
            "insertion_swaps":
                "Insertion Swaps",
            "removal_swaps":
                "Removal Swaps",
            "list_shifts":
                "List Reference Shifts",
            "heapify_iterations":
                "Heapify Iterations",
        }

        operations = selected[
            list(operation_columns)
        ].rename(
            columns=operation_columns
        ).transpose()

        st.dataframe(
            operations.astype(int),
            width="stretch",
        )

        st.caption(
            "Comparisons, swaps and shifts represent different "
            "types of algorithmic work. They are not equivalent "
            "CPU instructions."
        )

    # TAB 3: PEEK PERFORMANCE

    with tabs[2]:

        st.subheader("Retrieval Without Removal")

        c1, c2 = st.columns(2)

        c1.metric(
            "List Peek Latency",
            f"{list_row['peek_us']:.5f} us"
        )

        c2.metric(
            "Heap Peek Latency",
            f"{heap_row['peek_us']:.5f} us"
        )

        comparison_chart(
            filtered,
            "peek_us",
            "Average Peek Latency (microseconds)",
            log=True,
        )

        st.markdown(
            "**Unsorted list:** O(n) — searches the queue.  \n"
            "**Binary max-heap:** O(1) — accesses the root."
        )

        st.caption(
            "Each trial averages 100 peek requests. "
            "Very small timings are sensitive to measurement overhead."
        )

    # TAB 4: MEMORY

    with tabs[3]:

        st.subheader("Peak Queue Memory Allocation")

        c1, c2 = st.columns(2)

        c1.metric(
            "Unsorted List",
            f"{list_row['peak_memory_kib']:.2f} KiB"
        )

        c2.metric(
            "Binary Max-Heap",
            f"{heap_row['peak_memory_kib']:.2f} KiB"
        )

        comparison_chart(
            filtered,
            "peak_memory_kib",
            "Peak Allocation (KiB)",
        )

        st.info(
            "Both algorithms require O(n) storage. "
            "Memory measurements exclude preallocated patient "
            "objects and measure additional Python allocations "
            "during queue construction."
        )

    # TAB 5: VARIABILITY

    with tabs[4]:

        st.subheader("Runtime Variability Across Trials")

        trial_data = raw[
            (raw["scenario"] == scenario)
            & (raw["patients"] == population)
        ]

        trial_chart = trial_data.pivot(
            index="trial",
            columns="algorithm",
            values="total_ms",
        )

        st.line_chart(trial_chart)

        st.subheader("Descriptive Statistics")

        stats = selected[
            [
                "total_ms",
                "min_total_ms",
                "max_total_ms",
                "stdev_total_ms",
            ]
        ].rename(columns={
            "total_ms": "Median (ms)",
            "min_total_ms": "Minimum (ms)",
            "max_total_ms": "Maximum (ms)",
            "stdev_total_ms": "Standard Deviation (ms)",
        })

        st.dataframe(
            stats.round(6),
            width="stretch",
        )

        st.caption(
            "Five repeated trials are used per configuration. "
            "These statistics describe observed variability, "
            "not statistical confidence intervals."
        )

    # TAB 6: THEORY VS EXPERIMENT

    with tabs[5]:

        st.subheader("Mathematical Complexity Validation")

        st.markdown(
            "Removing all patients from an unsorted list "
            "requires the following number of priority comparisons:"
        )

        st.latex(
            r"C(n)=\sum_{k=1}^{n}(k-1)"
            r"=\frac{n(n-1)}{2}"
        )

        predicted = population * (population - 1) // 2

        c1, c2 = st.columns(2)

        c1.metric(
            "Theoretical List Comparisons",
            f"{predicted:,}"
        )

        c2.metric(
            "Measured List Comparisons",
            f"{list_row['removal_comparisons']:,.0f}"
        )

        if list_row["removal_comparisons"] == predicted:
            st.success(
                "Measured comparison count matches "
                "the mathematical prediction exactly."
            )
        else:
            st.warning(
                "Measured comparison count differs "
                "from the mathematical prediction."
            )

        st.subheader("Asymptotic Growth")

        n = sorted(
            filtered["patients"].unique()
        )

        first_n = n[0]

        theory = pd.DataFrame({
            "Patients": n,
            "Quadratic Growth": [
                (x / first_n) ** 2
                for x in n
            ],
            "Linearithmic Growth": [
                (x * math.log2(x))
                / (first_n * math.log2(first_n))
                for x in n
            ],
        }).set_index("Patients")

        measured = filtered.pivot(
            index="patients",
            columns="algorithm",
            values="total_comparisons",
        ).sort_index()

        measured = measured / measured.iloc[0]

        fig, ax = plt.subplots(figsize=(9, 5))

        for column in theory.columns:
            ax.plot(
                theory.index,
                theory[column],
                linestyle="--",
                label=column,
            )

        for column in measured.columns:
            ax.plot(
                measured.index,
                measured[column],
                marker="o",
                linewidth=2,
                color=COLORS[column],
                label=f"Measured {column}",
            )

        ax.set_xscale("log")
        ax.set_yscale("log")

        ax.set_xlabel("Number of Patients")
        ax.set_ylabel("Normalized Comparison Growth")

        ax.grid(alpha=0.2)
        ax.legend()

        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        st.caption(
            "All curves are normalized to 1 at the smallest "
            "population. The theoretical curves illustrate "
            "growth rates rather than exact heap operation counts."
        )

        complexity = pd.DataFrame({
            "Operation": [
                "Insertion",
                "Peek",
                "Removal",
                "Full Workload",
                "Storage",
            ],
            "Unsorted List": [
                "O(1) amortized",
                "Theta(n)",
                "Theta(n)",
                "Theta(n²)",
                "O(n)",
            ],
            "Binary Max-Heap": [
                "O(log n) amortized",
                "O(1)",
                "O(log n) amortized",
                "O(n log n)",
                "O(n)",
            ],
        })

        st.dataframe(
            complexity,
            hide_index=True,
            width="stretch",
        )

    # TAB 7: EXPERIMENTAL DATA

    with tabs[6]:

        st.subheader("Experimental Summary")

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch",
        )

        st.subheader("Individual Trial Results")

        st.dataframe(
            raw[raw["scenario"] == scenario],
            hide_index=True,
            width="stretch",
        )

        left, right = st.columns(2)

        with left:
            st.download_button(
                "Download Complete Summary CSV",
                data=results.to_csv(index=False),
                file_name="advanced_results.csv",
                mime="text/csv",
            )

        with right:
            st.download_button(
                "Download All Raw Trials",
                data=raw.to_csv(index=False),
                file_name="advanced_raw_results.csv",
                mime="text/csv",
            )

    st.divider()

    st.caption(
        "All results are derived from synthetic patient records. "
        "This application is an educational algorithm simulation, "
        "not a clinical decision-making system."
    )
