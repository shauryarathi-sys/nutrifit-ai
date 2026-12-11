import pandas as pd
from itertools import product

users = pd.read_csv("users.csv")
dishes = pd.read_csv("foods_master.csv")
dishes = dishes[dishes["reliable_price"].astype(str).isin(["True", "true", "1"])].copy()

def best_plan(user):
    if user["diet"] == "veg":
        pool = dishes[dishes["diet_final"] == "veg"]
    elif user["diet"] == "egg":
        pool = dishes[dishes["diet_final"].isin(["veg", "egg"])]
    else:
        pool = dishes

    targets = {
        "breakfast": user["kcal_target"] * 0.25,
        "lunch": user["kcal_target"] * 0.40,
        "dinner": user["kcal_target"] * 0.35,
    }

    b = pool[pool["meal_type"] == "breakfast"].copy()
    b["score"] = (
        (b["unit_serving_energy_kcal"] - targets["breakfast"]).abs() / targets["breakfast"]
        + b["cost_per_serving"] / max(user["daily_budget"], 1)
    )
    breakfast_candidates = b.nsmallest(20, "score")

    m = pool[pool["meal_type"] == "main"].copy()
    m["score_lunch"] = (
        (m["unit_serving_energy_kcal"] - targets["lunch"]).abs() / targets["lunch"]
        + m["cost_per_serving"] / max(user["daily_budget"], 1)
    )
    m["score_dinner"] = (
        (m["unit_serving_energy_kcal"] - targets["dinner"]).abs() / targets["dinner"]
        + m["cost_per_serving"] / max(user["daily_budget"], 1)
    )
    lunch_candidates = m.nsmallest(20, "score_lunch")
    dinner_candidates = m.nsmallest(20, "score_dinner")

    best = None
    best_score = 999999

    for breakfast, lunch, dinner in product(
        breakfast_candidates.itertuples(),
        lunch_candidates.itertuples(),
        dinner_candidates.itertuples(),
    ):
        if lunch.food_code == dinner.food_code:
            continue

        total_kcal = (
            breakfast.unit_serving_energy_kcal
            + lunch.unit_serving_energy_kcal
            + dinner.unit_serving_energy_kcal
        )
        total_protein = (
            breakfast.unit_serving_protein_g
            + lunch.unit_serving_protein_g
            + dinner.unit_serving_protein_g
        )
        total_cost = (
            breakfast.cost_per_serving
            + lunch.cost_per_serving
            + dinner.cost_per_serving
        )

        if total_cost > user["daily_budget"]:
            continue
        if total_protein < user["protein_target_g"] * 0.80:
            continue

        score = (
            abs(total_kcal - user["kcal_target"]) / user["kcal_target"] * 100
            + total_cost / user["daily_budget"] * 20
            - total_protein / user["protein_target_g"] * 10
        )

        if score < best_score:
            best_score = score
            best = (total_kcal, total_protein, total_cost)

    return best


results = []

for _, user in users.head(50).iterrows():
    plan = best_plan(user)

    if plan is None:
        results.append({
            "user_id": user["user_id"],
            "diet": user["diet"],
            "feasible": False,
        })
        continue

    total_kcal, total_protein, total_cost = plan

    results.append({
        "user_id": user["user_id"],
        "diet": user["diet"],
        "feasible": True,
        "kcal_target": user["kcal_target"],
        "kcal_achieved": total_kcal,
        "kcal_adherence_pct": 100 - abs(total_kcal - user["kcal_target"]) / user["kcal_target"] * 100,
        "protein_target": user["protein_target_g"],
        "protein_achieved": total_protein,
        "protein_pct": total_protein / user["protein_target_g"] * 100,
        "budget": user["daily_budget"],
        "cost": total_cost,
        "budget_used_pct": total_cost / user["daily_budget"] * 100,
    })

    print(f"{user['user_id']} done")

df = pd.DataFrame(results)
df.to_csv("evaluation_results.csv", index=False)

print("\n" + "=" * 60)
print("EVALUATION SUMMARY FOR 50 USERS")
print("=" * 60)
print(f"Feasible plans found: {df['feasible'].sum()} out of {len(df)}")
print(f"Success rate: {df['feasible'].mean() * 100:.1f}%")

feasible = df[df["feasible"] == True]

if len(feasible) > 0:
    print(f"Average calorie adherence: {feasible['kcal_adherence_pct'].mean():.1f}%")
    print(f"Average protein achieved: {feasible['protein_pct'].mean():.1f}% of target")
    print(f"Average budget used: {feasible['budget_used_pct'].mean():.1f}%")
    print("\nResults by diet:")
    print(feasible.groupby("diet")[["kcal_adherence_pct", "protein_pct", "budget_used_pct"]].mean().round(1))

print("\nSaved evaluation_results.csv")
print("Evaluation finished.")
