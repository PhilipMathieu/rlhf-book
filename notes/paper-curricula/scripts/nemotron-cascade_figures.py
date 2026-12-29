"""Figure generator for the Nemotron-Cascade note.

Writes figures/nemotron-cascade/scoreboard.png and (if plotly is installed)
scoreboard.plotly.html from the same data. Data source: Cascade 1 per-stage
results (arXiv:2512.13607, Tables 2 and 4-8), as tabulated in
../nemotron-cascade.md.

Run from the repo root:

    uv run python notes/paper-curricula/scripts/nemotron-cascade_figures.py
"""

from pathlib import Path

import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).resolve().parent.parent / "figures" / "nemotron-cascade"

STAGES = ["SFT", "RLHF", "IF", "Math", "Code", "SWE"]


def scoreboard_data():
    """Rows are benchmarks, columns are stages after each Cascade 1 stage."""
    return {
        "ArenaHard (chat)": [70.0, 90.1, 88.0, 87.0, 87.8, 87.9],
        "IFEval (strict)": [70.8, 50.1, 90.4, 92.1, 90.7, 90.2],
        "IFBench": [21.2, 24.5, 40.5, 40.4, 38.1, 40.8],
        "AIME 2025": [72.8, 75.0, 75.2, 81.9, 80.5, 80.1],
        "AIME 2024": [83.6, 86.1, 86.2, 90.2, 89.1, 89.5],
        "LiveCodeBench v5": [59.2, 70.2, 70.2, 70.6, 75.3, 74.3],
        "LiveCodeBench v6": [56.7, 67.2, 66.7, 67.4, 71.5, 71.1],
        "SWE-bench": [26.1, 28.2, 28.3, 30.6, 31.6, 37.2],
        "GPQA": [63.5, 66.8, 66.1, 65.7, 67.4, 66.5],
        "MMLU-Pro": [74.4, 77.8, 74.5, 75.0, 75.3, 75.7],
    }


def write_png(data):
    benchmarks = list(data.keys())
    scores = [data[b] for b in benchmarks]

    fig, ax = plt.subplots(figsize=(7.5, 6))
    im = ax.imshow(scores, cmap="RdYlGn", vmin=20, vmax=95, aspect="auto")
    ax.set_xticks(range(len(STAGES)), STAGES)
    ax.set_yticks(range(len(benchmarks)), benchmarks)
    ax.set_xlabel("Cascade 1 stage (in curriculum order)")
    ax.set_title("Score after each Cascade 1 stage (arXiv:2512.13607)")

    for i, row in enumerate(scores):
        for j, v in enumerate(row):
            delta = ""
            if j > 0:
                d = v - row[j - 1]
                if abs(d) >= 1.0:
                    delta = f" ({d:+.1f})"
            ax.text(j, i, f"{v:.1f}{delta}", ha="center", va="center", fontsize=7.5)

    fig.colorbar(im, ax=ax, label="score (%)", shrink=0.8)
    fig.tight_layout()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_DIR / "scoreboard.png", dpi=200)
    plt.close(fig)


def write_plotly(data):
    try:
        import plotly.graph_objects as go
    except ImportError:
        print("plotly not installed; skipped scoreboard.plotly.html")
        return
    benchmarks = list(data.keys())
    scores = [data[b] for b in benchmarks]
    hover = [
        [
            f"{benchmarks[i]} after {STAGES[j]}: {v:.1f}"
            + (f" ({v - scores[i][j - 1]:+.1f} vs previous)" if j else "")
            for j, v in enumerate(row)
        ]
        for i, row in enumerate(scores)
    ]
    fig = go.Figure(
        data=go.Heatmap(
            z=scores,
            x=STAGES,
            y=benchmarks,
            text=hover,
            hovertemplate="%{text}<extra></extra>",
            colorscale="RdYlGn",
            zmin=20,
            zmax=95,
        )
    )
    fig.update_layout(
        title="Score after each Cascade 1 stage (arXiv:2512.13607)",
        xaxis_title="Cascade 1 stage (in curriculum order)",
        height=520,
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.write_html(
        OUT_DIR / "scoreboard.plotly.html",
        include_plotlyjs="cdn",
        full_html=False,
    )


def main():
    data = scoreboard_data()
    write_png(data)
    write_plotly(data)
    print(f"wrote figures to {OUT_DIR}")


if __name__ == "__main__":
    main()
