"""Charts for the Checkpoint 4 deck. Figures from docs/deck/research-notes.md (Gold tables, 24 Nov 2026)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

for f in ("C:/Windows/Fonts/bahnschrift.ttf",):
    fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Bahnschrift", "font.size": 15, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#3A4A5C", "axes.labelcolor": "#13293D",
                     "xtick.color": "#13293D", "ytick.color": "#13293D", "savefig.dpi": 200})
INK, HEAT, HEAT_L, RAIN, RAIN_L, GREY = "#13293D", "#E4572E", "#F4A492", "#008F8C", "#7FCAC7", "#8A94A0"

# 1. Best trigger per state: miss rate, corn and soybeans (best_trigger_region)
states = ["Indiana", "Illinois", "Iowa", "Nebraska", "Minnesota"]
kind = ["heat", "heat", "heat", "rain", "rain"]
corn = [10.9, 15.7, 31.7, 27.6, 54.8]
soy = [17.0, 24.1, 23.3, 34.8, 50.4]
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.set_ylim(4.7, -1.6)
y = range(len(states))
for i in y:
    c, cl = (HEAT, HEAT_L) if kind[i] == "heat" else (RAIN, RAIN_L)
    ax.barh(i - 0.2, corn[i], 0.38, color=c)
    ax.barh(i + 0.2, soy[i], 0.38, color=cl)
    ax.text(corn[i] + 1, i - 0.2, f"{corn[i]:.0f}%", va="center", fontsize=14, color=INK)
    ax.text(soy[i] + 1, i + 0.2, f"{soy[i]:.0f}%", va="center", fontsize=13, color=GREY)
ax.axvline(72, color=INK, ls="--", lw=1.5)
ax.text(73, -0.75, "random trigger misses ~69-74%", ha="left", va="center", fontsize=13, color=INK)
ax.set_yticks(list(y), states, fontsize=16)
ax.set_xlim(0, 100)
ax.set_xlabel("Loss years with no payout (miss rate), %")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=HEAT, label="Heat-day trigger, corn"), Patch(color=HEAT_L, label="Heat-day trigger, soybeans"),
                   Patch(color=RAIN, label="Rainfall trigger, corn"), Patch(color=RAIN_L, label="Rainfall trigger, soybeans")],
          loc="upper left", frameon=False, fontsize=12, ncol=2, bbox_to_anchor=(0.0, 1.0))
fig.tight_layout()
fig.savefig("img/chart_trigger.png", transparent=True)

# 2. Miss rate by station distance, corn, pay 1 year in 5 (trigger_eval_dist_band)
bands = ["0-10 km", "10-20 km", "20-30 km"]
heat = [32.7, 31.8, 32.4]
rain = [53.1, 50.6, 63.9]
fig, ax = plt.subplots(figsize=(9, 5.6))
x = range(3)
ax.bar([i - 0.2 for i in x], heat, 0.38, color=HEAT, label="Days above 35 °C")
ax.bar([i + 0.2 for i in x], rain, 0.38, color=RAIN, label="Season rainfall")
for i in x:
    ax.text(i - 0.2, heat[i] + 1.2, f"{heat[i]:.0f}%", ha="center", fontsize=15, color=INK)
    ax.text(i + 0.2, rain[i] + 1.2, f"{rain[i]:.0f}%", ha="center", fontsize=15, color=INK)
ax.set_xticks(list(x), bands, fontsize=16)
ax.set_ylim(0, 75)
ax.set_ylabel("Corn miss rate, %")
ax.set_xlabel("Distance from county to weather station")
ax.legend(frameon=False, loc="upper left", fontsize=14)
fig.tight_layout()
fig.savefig("img/chart_distance.png", transparent=True)
print("charts written")
