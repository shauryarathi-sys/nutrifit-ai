import pandas as pd
from itertools import product

users = pd.read_csv("users.csv")
dishes = pd.read_csv("foods_master.csv")

# Keep only dishes whose price is reliable
dishes = dishes[dishes["reliable_price"].astype(str).isin(["True", "true", "1"])].copy()

def allowed_dishes(user):
    if user["diet"] == "veg":
        return dishes[dishes["diet_final"] == "veg"]
    if user["diet"] == "egg":
        return dishes[dishes["diet_final"].isin(["veg", "egg"])]
    return dishes

def best_plan(user):
    pool = allowed_dishes(user)

    # Daily calorie split
    targets = {
        "breakfast": user["kcal_target"] * 0.25,
        "lunch": user["kcal_target"] * 0.40,
        "dinner": user["kcal_target"] * 0.35,
    }

    candidates = {}

    # Breakfast candidates
    b = pool[pool["meal_type"] == "breakfast"].copy()
    b["score"] = (
        (b["unit_serving_energy_kcal"] - targets["breakfast"]).abs() / targets["breakfast"]
        + b["cost_per_serving"] / max(user["daily_budget"], 1)
    )
    candidates["breakfast"] = b.nsmallest(25, "score")

    # Lunch and dinner can both be main dishes, but not the same dish
    m = pool[pool["meal_type"] == "main"].copy()
    m["score_lunch"] = (
        (m["unit_serving_energy_kcal"] - targets["lunch"]).abs() / targets["lunch"]
        + m["cost_per_serving"] / max(user["daily_budget"], 1)
    )
    m["score_dinner"] = (
        (m["unit_serving_energy_kcal"] - targets["dinner"]).abs() / targets["dinner"]
        + m["cost_per_serving"] / max(user["daily_budget"], 1)
    )
    candidates["lunch"] = m.nsmallest(25, "score_lunch")
    candidates["dinner"] = m.nsmallest(25, "score_dinner")

    best = None
    best_score = 999999

    for breakfast, lunch, dinner in product(
        candidates["breakfast"].itertuples(),
        candidates["lunch"].itertuples(),
        candidates["dinner"].itertuples(),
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

        # Lower score is better
        score = (
            abs(total_kcal - user["kcal_target"]) / user["kcal_target"] * 100
            + total_cost / user["daily_budget"] * 20
            - total_protein / user["protein_target_g"] * 10
        )

        if score < best_score:
            best_score = score
            best = (breakfast, lunch, dinner, total_kcal, total_protein, total_cost)

    return best

for _, user in users.head(5).iterrows():
    plan = best_plan(user)

    print("\n" + "=" * 70)
    print(f"User: {user['user_id']} | Diet: {user['diet']} | Goal: {user['goal']}")
    print(f"Target: {user['kcal_target']:.0f} kcal, {user['protein_target_g']:.0f}g protein, Rs.{user['daily_budget']:.0f}")

    if plan is None:
        print("No feasible 3-meal plan found within budget and protein limit.")
        continue

    breakfast, lunch, dinner, total_kcal, total_protein, total_cost = plan

    for meal_name, dish in [
        ("Breakfast", breakfast),
        ("Lunch", lunch),
        ("Dinner", dinner),
    ]:
        print(
            f"{meal_name:9s}: {dish.food_name:45s} "
            f"{dish.unit_serving_energy_kcal:.0f} kcal | "
            f"{dish.unit_serving_protein_g:.1f}g protein | "
            f"Rs.{dish.cost_per_serving:.0f}"
        )

    print(
        f"TOTAL    : {total_kcal:.0f} kcal | "
        f"{total_protein:.1f}g protein | Rs.{total_cost:.0f}"
    )
    print("Plan is within budget and meets at least 80% protein target.")

print("\nBudget optimizer finished.")
