import json

import matplotlib.pyplot as plt

with open("results.json") as file:
    rows = json.load(file)

names = [row["scheduler"] for row in rows]
colors = ["#999999", "#2a7de1"]

figure, axes = plt.subplots(1, 3, figsize=(12, 4))

axes[0].bar(names, [row["urgent_deadline_hit_rate"] * 100 for row in rows], color=colors)
axes[0].set_title("Urgent deadlines met (%)")
axes[0].set_ylim(0, 100)

axes[1].bar(names, [row["urgent_p95"] for row in rows], color=colors)
axes[1].set_title("Urgent p95 latency (seconds)")

axes[2].bar(names, [row["batch_avg_latency"] for row in rows], color=colors)
axes[2].set_title("Batch average latency (seconds)")

plt.tight_layout()
plt.savefig("results.png", dpi=150)
print("Saved results.png")