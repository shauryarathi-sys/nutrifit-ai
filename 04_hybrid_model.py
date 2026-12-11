import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans

print("=" * 60)
print("HYBRID RECOMMENDER MODEL")
print("=" * 60)

users = pd.read_csv("users.csv")
dishes = pd.read_csv("foods_master.csv")
print(f"Users: {len(users)}, Dishes: {len(dishes)}")

# ---------- 1. Content-based part ----------
dishes["feature_desc"] = (
    dishes["diet_final"].astype(str) + " " +
    dishes["meal_type"].astype(str) + " " +
    dishes["food_name"].astype(str) + " " +
    dishes["unit_serving_energy_kcal"].astype(str) + " kcal"
)

tfidf = TfidfVectorizer(stop_words="english")
dish_matrix = tfidf.fit_transform(dishes["feature_desc"])
print("Dish matrix shape:", dish_matrix.shape)

def user_preference(u):
    pref = [u["diet"]]
    if u["goal"] == "lose":
        pref.append("low calorie")
    elif u["goal"] == "gain":
        pref.append("high protein")
    else:
        pref.append("balanced")
    return " ".join(pref)

# ---------- 2. Collaborative part: cluster users by NUMBERS ----------
diet_map = {"veg": 0, "egg": 1, "non-veg": 2}
goal_map = {"lose": 0, "maintain": 1, "gain": 2}
act_map = {"sedentary": 0, "light": 1, "moderate": 2, "active": 3}

features = pd.DataFrame({
    "diet": users["diet"].map(diet_map),
    "goal": users["goal"].map(goal_map),
    "activity": users["activity"].map(act_map),
    "budget": users["daily_budget"] / 100.0,
    "kcal": users["kcal_target"] / 1000.0,
})

kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
users["cluster"] = kmeans.fit_predict(features)
print("Cluster sizes:", users["cluster"].value_counts().to_dict())

# One average preference vector for each cluster
cluster_vectors = {}
for cluster_id, group in users.groupby("cluster"):
    prefs = [user_preference(row) for _, row in group.iterrows()]
    cluster_vectors[cluster_id] = np.asarray(tfidf.transform(prefs).mean(axis=0))

# ---------- 3. Hybrid recommendation ----------
def recommend_hybrid(user_id, n=5):
    u = users[users["user_id"] == user_id].iloc[0]

    # content score
    user_vec = tfidf.transform([user_preference(u)])
    content_score = cosine_similarity(user_vec, dish_matrix).flatten()

    # collaborative score = how much this user's cluster likes the dish
    cluster_score = cosine_similarity(cluster_vectors[u["cluster"]], dish_matrix).flatten()

    # final score: 60% content + 40% collaborative
    final_score = 0.6 * content_score + 0.4 * cluster_score

    # hard diet rule: never show wrong diet
    if u["diet"] == "veg":
        allowed = dishes["diet_final"] == "veg"
    elif u["diet"] == "egg":
        allowed = dishes["diet_final"].isin(["veg", "egg"])
    else:
        allowed = dishes["diet_final"].isin(["veg", "egg", "non-veg"])
    final_score[~allowed.values] = -1

    # budget rule: per-meal budget is roughly daily budget / 3
    per_meal_budget = u["daily_budget"] / 3
    over_budget = dishes["cost_per_serving"].values > per_meal_budget
    final_score[over_budget] -= 0.5

    top_idx = final_score.argsort()[::-1][:n]
    recs = dishes.iloc[top_idx][["food_name", "diet_final", "meal_type",
                                  "cost_per_serving", "unit_serving_energy_kcal"]].copy()
    recs["hybrid_score"] = np.round(final_score[top_idx], 3)
    return recs, u

for uid in users["user_id"].unique()[:3]:
    recs, u = recommend_hybrid(uid)
    print(f"\nUser {uid}: diet={u['diet']}, goal={u['goal']}, budget=Rs.{u['daily_budget']:.0f}, cluster={int(u['cluster'])}")
    print(recs.to_string(index=False))

print("\nDone. Hybrid model ran successfully.")
