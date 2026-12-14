"""Generate dark-theme executive benchmark charts from live AlloyDB Express & Cloud Run measurements."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "#0B0F17",
    "axes.facecolor": "#121826",
    "axes.edgecolor": "#263249",
    "axes.labelcolor": "#CBD5E1",
    "xtick.color": "#93A2BD",
    "ytick.color": "#93A2BD",
    "text.color": "#EEF2F8",
    "font.family": "DejaVu Sans",
    "grid.color": "#1F2A40",
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
})

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(14.0, 5.6), dpi=180, gridspec_kw={"width_ratios": [1.32, 1.08]}
)
fig.patch.set_facecolor("#0B0F17")

# --- Panel 1: Smart Batching Scaling Curve (6..100 rows) + Precomputed Online Read ---
rows_meas = np.array([6, 12, 36, 50])
aifa_meas = np.array([20.92, 20.81, 21.03, 20.97])  # Live warm measured seconds

rows_ext = np.array([6, 12, 25, 36, 50, 75, 100])
scalar_line = rows_ext * 0.6339  # Warm scalar: 633.9 ms/row

ax1.plot(rows_ext, scalar_line, color="#F59E0B", linewidth=2.5, linestyle="--",
         label="Row-by-Row Scalar (accel=off · 634 ms/row)")
ax1.scatter([6], [3.80], color="#F59E0B", s=90, zorder=5, edgecolor="#0B0F17", linewidth=1.4)
ax1.annotate("3.8s\n(meas.)", (6, 3.80), textcoords="offset points", xytext=(-2, 12),
             ha="center", fontsize=7.8, color="#FCD34D", fontweight="bold")
ax1.scatter([50], [31.69], color="#F59E0B", s=68, zorder=5, marker="D")
ax1.annotate("31.7s est.", (50, 31.69), textcoords="offset points", xytext=(9, -12),
             fontsize=8.0, color="#FCD34D", fontweight="bold")
ax1.scatter([100], [63.39], color="#F59E0B", s=72, zorder=5, marker="D")
ax1.annotate("63.4s est.", (100, 63.39), textcoords="offset points", xytext=(-66, -13),
             fontsize=8.1, color="#FCD34D", fontweight="bold")

# Warm AIFunctionApply flat O(1) curve + 100-row projection + cold full batch marker
ax1.plot(rows_meas, aifa_meas, color="#10B981", linewidth=3.2, marker="o", markersize=8.5,
         markeredgecolor="#0B0F17", markeredgewidth=1.4,
         label="Smart Batching AIFunctionApply (warm meas.)")
ax1.plot([50, 75, 100], [20.97, 21.1, 21.3], color="#10B981", linewidth=2.2, linestyle=":", alpha=0.88,
         label="Warm O(1) trend (100-row cost: 25× lower)")
ax1.scatter([100], [42.7], color="#A78BFA", s=95, zorder=6, marker="s", edgecolor="#0B0F17", linewidth=1.4,
            label="Full 100-row cold precompute + HTAP (42.7s)")
ax1.annotate("42.7s live\n(cold + Top-100 write\n25× lower EXPLAIN cost)", (100, 42.7),
             textcoords="offset points", xytext=(-112, -2), fontsize=7.4, color="#DDD6FE",
             fontweight="bold", ha="center", va="center",
             arrowprops=dict(arrowstyle="->", color="#A78BFA", lw=1.2, shrinkA=4, shrinkB=7),
             bbox=dict(boxstyle="round,pad=0.30", fc="#1B1633", ec="#A78BFA", alpha=0.94))

# Stagger 6 & 12 labels so zero overlap
label_offsets = {6: (0, 11), 12: (8, -16), 36: (6, -16), 50: (0, -16)}
for x, y in zip(rows_meas, aifa_meas):
    dx, dy = label_offsets[int(x)]
    ax1.annotate(f"{y:.1f}s", (x, y), textcoords="offset points", xytext=(dx, dy),
                 ha="center", fontsize=7.9, color="#6EE7B7", fontweight="bold")

# Precomputed online read baseline — placed clearly to the right of the 3.8s dot
ax1.axhline(0.0387, color="#38BDF8", linewidth=2.4, alpha=0.92)
ax1.text(68.5, 3.1, "Precomputed Top-100 read: 38.7 ms (~600× faster than 23.1s live AI)",
         color="#7DD3FC", fontsize=7.5, fontweight="bold", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.22", fc="#0B1B2B", ec="#38BDF8", lw=0.9, alpha=0.92))

# Crossover shading
ax1.axvline(33, color="#38BDF8", linestyle=":", linewidth=1.5, alpha=0.85)
ax1.text(34.8, 52.0, "Crossover\n(~33 rows)", color="#7DD3FC", fontsize=7.9, fontweight="bold")
ax1.axvspan(0, 33, color="#F59E0B", alpha=0.05)
ax1.axvspan(33, 106, color="#10B981", alpha=0.06)
ax1.text(16.5, 62.5, "Adaptive Scalar\n(Interactive Top-K)", color="#FCD34D", fontsize=8.0, ha="center", fontweight="bold")
ax1.text(69.5, 62.5, "Offline Smart Batching Wins\n(1.51× at 50 · 25× lower cost at 100)", color="#6EE7B7", fontsize=8.0, ha="center", fontweight="bold")

ax1.set_title("Smart Batching Scaling Curve & Precomputed Top-100 (PG 18.4)", fontsize=11.8, fontweight="bold", pad=11, color="#EEF2F8")
ax1.set_xlabel("Catalog Rows Filtered by ai.if()", fontsize=10.0, labelpad=7)
ax1.set_ylabel("Wall-Clock Latency (seconds)", fontsize=10.0, labelpad=7)
ax1.set_xlim(0, 106)
ax1.set_ylim(-1.6, 69)
ax1.grid(True)
ax1.legend(loc="center left", bbox_to_anchor=(0.01, 0.59), fontsize=7.0, frameon=True, facecolor="#0D1320", edgecolor="#263249")

# --- Panel 2: Key Production Live Latencies (Cloud Run rev 00006 + Express) ---
labels = [
    "Pooled Connector (mTLS)",
    "Audit Dashboard DB",
    "Miami Trip Switch (Top 100)",
    "Precomputed Top-100 Read",
    "Cached Virtual Try-On",
    "Iceberg 50K Agg (GCS)",
    "Hybrid Search (warm)",
    "3-Way Iceberg HTAP Join",
    "Future Travel Top-100 (warm)",
    "Try-On: 3.1-flash-lite-img",
    "Try-On: 2.5-flash-img (old)",
]
vals_s = [0.0012, 0.022, 0.036, 0.0387, 0.255, 0.3015, 0.492, 0.5837, 0.913, 3.71, 11.4]
disp = [
    "1.2 ms", "22 ms", "36 ms", "38.7 ms", "255 ms",
    "301 ms", "492 ms", "584 ms", "913 ms", "3.71 s (3.1×↑)", "11.4 s"
]
colors = [
    "#38BDF8", "#10B981", "#10B981", "#10B981", "#A78BFA",
    "#38BDF8", "#10B981", "#38BDF8", "#38BDF8", "#A78BFA", "#475569"
]

y_pos = np.arange(len(labels))
bars = ax2.barh(y_pos, vals_s, color=colors, height=0.66, edgecolor="#0B0F17", linewidth=0.8)
ax2.set_yticks(y_pos)
ax2.set_yticklabels(labels, fontsize=8.4)
ax2.invert_yaxis()
ax2.set_xlabel("Measured Latency (seconds)", fontsize=10.0, labelpad=7)
ax2.set_title("Live Production Latencies (Cloud Run us-west1)", fontsize=11.8, fontweight="bold", pad=11, color="#EEF2F8")
ax2.set_xlim(0, 14.2)
ax2.grid(True, axis="x")

for bar, txt in zip(bars, disp):
    w = bar.get_width()
    col = "#94A3B8" if "11.4" in txt else "#EEF2F8"
    ax2.text(w + 0.22, bar.get_y() + bar.get_height() / 2, txt, va="center", fontsize=8.0, fontweight="bold", color=col)

# Clean highlight card in upper-right open space
ax2.text(
    9.55, 2.7,
    "Key Production Wins\n\n"
    "Storefront Load (Top 100)\n"
    "23.1s → 38.7 ms (~600× faster)\n\n"
    "100-Row EXPLAIN Cost\n"
    "12.5M → 500K (25× lower)\n\n"
    "Gemini 4 Neon vs Argon\n"
    "$3/$15 vs $4/$20 (25% cheaper)\n\n"
    "Try-On Model Upgrade\n"
    "11.4s → 3.71s (3.1× faster)\n\n"
    "Express Cluster + Primary\n"
    "6.0 seconds · $0 idle",
    fontsize=7.6, color="#6EE7B7", ha="center", va="center", fontweight="bold",
    parse_math=False,
    bbox=dict(boxstyle="round,pad=0.55", fc="#0D221D", ec="#10B981", linewidth=1.4, alpha=0.95),
)

fig.suptitle(
    "AuraRec AI — Verified Live Benchmarks on AlloyDB Express PG 18.4 + Cloud Run (rev 00006-jb4, us-west1)",
    fontsize=13.4, fontweight="bold", y=0.98, color="#FFFFFF",
)
plt.tight_layout(rect=[0, 0.01, 1, 0.93])
out_path = OUT / "live-benchmarks-chart.png"
fig.savefig(out_path, facecolor="#0B0F17", dpi=180)
plt.close(fig)
print(f"Saved: {out_path} ({out_path.stat().st_size/1024:.1f} KB)")
