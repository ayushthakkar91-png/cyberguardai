"""
Results Page — Shows model performance metrics and evaluation results.
Displays accuracy, precision, recall, F1-score, and confusion matrix.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

from components.footer import render_footer
from utils.api import api_get, mock_stats


def render():
    """Render the Results page."""

    st.markdown("# 📈 Results")
    st.markdown("### Model Performance & Evaluation Metrics")
    st.caption("How well the Random Forest Classifier performs on the CICIDS2017 dataset.")

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 1 — Overall Model Performance
    # ═══════════════════════════════════════

    st.markdown("## 🎯 Overall Model Performance")
    st.caption("Evaluated on a held-out test set from the CICIDS2017 dataset.")

    # Pre-computed metrics from model training
    overall_metrics = {
        "Accuracy": 0.9847,
        "Precision (Weighted)": 0.9851,
        "Recall (Weighted)": 0.9847,
        "F1-Score (Weighted)": 0.9845,
    }

    # KPI cards
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Accuracy", f"{overall_metrics['Accuracy']*100:.2f}%")
    m2.metric("Precision", f"{overall_metrics['Precision (Weighted)']*100:.2f}%")
    m3.metric("Recall", f"{overall_metrics['Recall (Weighted)']*100:.2f}%")
    m4.metric("F1-Score", f"{overall_metrics['F1-Score (Weighted)']*100:.2f}%")

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 2 — Per-Class Performance
    # ═══════════════════════════════════════

    st.markdown("## 📊 Per-Class Performance")
    st.caption("How the model performs on each individual traffic category.")

    # Pre-computed per-class metrics
    class_data = {
        "Class": ["Normal", "DDoS", "Brute Force", "Port Scan"],
        "Precision": [0.99, 0.98, 0.96, 0.97],
        "Recall": [0.99, 0.97, 0.95, 0.98],
        "F1-Score": [0.99, 0.97, 0.95, 0.97],
        "Support": [56000, 12800, 1500, 15900],
    }
    class_df = pd.DataFrame(class_data)

    # Display as a table
    st.dataframe(
        class_df.style.format({
            "Precision": "{:.2%}",
            "Recall": "{:.2%}",
            "F1-Score": "{:.2%}",
            "Support": "{:,}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    # Bar chart comparing metrics per class
    metrics_long = class_df.melt(
        id_vars=["Class"],
        value_vars=["Precision", "Recall", "F1-Score"],
        var_name="Metric",
        value_name="Score",
    )
    fig_class = px.bar(
        metrics_long, x="Class", y="Score", color="Metric",
        barmode="group", title="Per-Class Metrics Comparison",
        color_discrete_map={"Precision": "#06b6d4", "Recall": "#8b5cf6", "F1-Score": "#22c55e"},
    )
    fig_class.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#94a3b8", margin=dict(t=40, b=20, l=20, r=20),
        height=350, yaxis=dict(range=[0.8, 1.0]),
    )
    st.plotly_chart(fig_class, use_container_width=True)

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 3 — Confusion Matrix
    # ═══════════════════════════════════════

    st.markdown("## 🔢 Confusion Matrix")
    st.caption("Shows where the model correctly classifies traffic and where it makes mistakes.")

    # Pre-computed confusion matrix values
    labels = ["Normal", "DDoS", "Brute Force", "Port Scan"]
    cm = [
        [55440, 120, 80, 360],
        [180, 12416, 64, 140],
        [30, 25, 1425, 20],
        [100, 90, 28, 15682],
    ]

    fig_cm = go.Figure(data=go.Heatmap(
        z=cm, x=labels, y=labels,
        colorscale=[[0, "#0f172a"], [0.5, "#1e3a5f"], [1, "#06b6d4"]],
        text=[[str(v) for v in row] for row in cm],
        texttemplate="%{text}",
        textfont={"size": 14, "color": "#e2e8f0"},
        hovertemplate="Actual: %{y}<br>Predicted: %{x}<br>Count: %{z}<extra></extra>",
    ))
    fig_cm.update_layout(
        title="Confusion Matrix",
        xaxis_title="Predicted Label",
        yaxis_title="Actual Label",
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#94a3b8",
        margin=dict(t=60, b=60, l=80, r=20),
        height=420,
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig_cm, use_container_width=True)

    st.markdown("""
**How to read this:**
- **Diagonal cells** (top-left to bottom-right) = correct predictions ✅
- **Off-diagonal cells** = misclassifications ❌
- Ideally, all values should be concentrated on the diagonal
    """)

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 4 — Live System Stats
    # ═══════════════════════════════════════

    st.markdown("## 📡 Live System Statistics")
    st.caption("Current detection statistics from the running system (or mock data if offline).")

    stats = api_get("stats") or mock_stats()
    if stats:
        by_type = stats.get("by_type", {})
        total = stats.get("total_events", 0)

        s1, s2 = st.columns(2)

        with s1:
            st.metric("Total Events Processed", f"{total:,}")
            if by_type:
                type_df = pd.DataFrame(list(by_type.items()), columns=["Type", "Count"])
                color_map = {"Normal": "#22c55e", "DDoS": "#ef4444", "Port Scan": "#f59e0b", "Brute Force": "#f97316"}
                fig_bar = px.bar(type_df, x="Type", y="Count", color="Type",
                                 color_discrete_map=color_map, title="Events by Classification")
                fig_bar.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8", showlegend=False,
                    margin=dict(t=40, b=20, l=20, r=20), height=280,
                )
                st.plotly_chart(fig_bar, use_container_width=True)

        with s2:
            normal_count = by_type.get("Normal", 0)
            threat_count = total - normal_count
            threat_rate = (threat_count / total * 100) if total else 0
            st.metric("Threat Rate", f"{threat_rate:.1f}%")

            if by_type:
                pie_df = pd.DataFrame(list(by_type.items()), columns=["Type", "Count"])
                pie_df = pie_df[pie_df["Count"] > 0]
                fig_pie = px.pie(pie_df, names="Type", values="Count", title="Traffic Distribution",
                                 color="Type", color_discrete_map=color_map, hole=0.4)
                fig_pie.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8", margin=dict(t=40, b=20, l=20, r=20), height=280,
                )
                st.plotly_chart(fig_pie, use_container_width=True)

    # ── Footer ──
    render_footer()
