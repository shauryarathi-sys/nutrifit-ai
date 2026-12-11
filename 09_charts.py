import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("evaluation_results.csv")
feasible = df[df["feasible"] == True]

summary = feasible.groupby("diet")[
    ["kcal_adherence_pct", "protein_pct", "budget_used_pct"]
].mean().round(1)

print(summary)

plt.figure(figsize=(9, 5))

x = range(len(summary))
width = 0.25

plt.bar([i - width for i in x], summary["kcal_adherence_pct"], width=width, label="Calorie adherence %")
plt.bar(x, summary["protein_pct"], width=width, label="Protein achieved %")
plt.bar([i + width for i in x], summary["budget_used_pct"], width=width, label="Budget used %")

plt.xticks(list(x), summary.index)
plt.ylabel("Percentage (%)")
plt.title("NutriFit AI Performance by Diet Type")
plt.legend()
plt.tight_layout()
plt.savefig("chart_diet_comparison.png", dpi=300)

print("Chart saved as chart_diet_comparison.png")
