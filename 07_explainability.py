import pandas as pd

dishes = pd.read_csv("foods_master.csv")
users = pd.read_csv("users.csv")

# Make sure only dishes with reliable prices are used
dishes = dishes[dishes["reliable_price"].astype(str).isin(["True", "true", "1"])].copy()

user = users.iloc[0]

print("=" * 70)
print("USER PROFILE")
print("=" * 70)
print(f"User ID   : {user['user_id']}")
print(f"Diet      : {user['diet']}")
print(f"Goal      : {user['goal']}")
print(f"Calories  : {user['kcal_target']:.0f} kcal/day")
print(f"Protein   : {user['protein_target_g']:.0f} g/day")
print(f"Budget    : Rs.{user['daily_budget']:.0f}/day")
print()

# ---------- Filter dishes by diet ----------
if user["diet"] == "veg":
    pool = dishes[dishes["diet_final"] == "veg"]
elif user["diet"] == "egg":
    pool = dishes[dishes["diet_final"].isin(["veg", "egg"])]
else:
    pool = dishes

# ---------- Pick best breakfast ----------
breakfast_pool = pool[pool["meal_type"] == "breakfast"].copy()
breakfast_target = user["kcal_target"] * 0.25

breakfast_pool["calorie_diff"] = abs(
    breakfast_pool["unit_serving_energy_kcal"] - breakfast_target
)

best_breakfast = breakfast_pool.sort_values(
    ["calorie_diff", "cost_per_serving"]
).iloc[0]

print("=" * 70)
print("WHY THIS BREAKFAST WAS CHOSEN")
print("=" * 70)
print(f"Dish            : {best_breakfast['food_name']}")
print(f"Calories        : {best_breakfast['unit_serving_energy_kcal']:.0f} kcal "
      f"(target around {breakfast_target:.0f} kcal)")
print(f"Protein         : {best_breakfast['unit_serving_protein_g']:.1f} g")
print(f"Cost            : Rs.{best_breakfast['cost_per_serving']:.2f}")
print(f"Meal type       : {best_breakfast['meal_type']}")
print(f"Diet type       : {best_breakfast['diet_final']}")
print()
print("Reason: This dish is closest to the breakfast calorie target")
print("        among affordable dishes matching the user's diet.")
print()

# ---------- Counterfactual: cheaper alternative ----------
cheaper = breakfast_pool[
    breakfast_pool["cost_per_serving"] < best_breakfast["cost_per_serving"]
].copy()

if len(cheaper) > 0:
    cheaper["calorie_diff"] = abs(
        cheaper["unit_serving_energy_kcal"] - breakfast_target
    )
    alternative = cheaper.sort_values("calorie_diff").iloc[0]

    saved = best_breakfast["cost_per_serving"] - alternative["cost_per_serving"]
    calorie_change = (
        alternative["unit_serving_energy_kcal"]
        - best_breakfast["unit_serving_energy_kcal"]
    )

    print("=" * 70)
    print("COUNTERFACTUAL SUGGESTION")
    print("=" * 70)
    print(f"Instead of: {best_breakfast['food_name']} "
          f"(Rs.{best_breakfest if False else best_breakfast['cost_per_serving']:.2f})")
    print(f"You could choose: {alternative['food_name']}")
    print(f"  Cost    : Rs.{alternative['cost_per_serving']:.2f}")
    print(f"  Calories: {alternative['unit_serving_energy_kcal']:.0f} kcal")
    print(f"  Protein : {alternative['unit_serving_protein_g']:.1f} g")
    print()
    print(f"If you switch, you would save Rs.{saved:.2f} per serving")
    print(f"and your calories would change by {calorie_change:+.0f} kcal.")
else:
    print("No cheaper breakfast alternative was found.")

print()
print("Explainability module finished.")
