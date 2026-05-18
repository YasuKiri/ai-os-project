from typing import List, Dict
import math

# =========================================================
# ■ FEATURE VECTOR
# =========================================================
FEATURE_KEYS = [
    "pain",
    "money",
    "urgency",
    "clarity",
    "competition",
    "execution_cost"
]


# =========================================================
# ■ VECTORIZE
# =========================================================
def to_vector(features: Dict) -> List[float]:
    return [float(features.get(k, 0.0)) for k in FEATURE_KEYS]


# =========================================================
# ■ DISTANCE
# =========================================================
def distance(a: List[float], b: List[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


# =========================================================
# ■ SIMPLE CLUSTERING
# =========================================================
def cluster_logs(logs: List[Dict], k: int = 3, iterations: int = 10):

    if not logs:
        return [], [], []

    vectors = [to_vector(l["features"]) for l in logs]

    real_k = min(k, len(vectors))
    centroids = vectors[:real_k]
    clusters = [[] for _ in range(real_k)]

    for _ in range(iterations):

        clusters = [[] for _ in range(real_k)]

        # assign
        for i, v in enumerate(vectors):
            dists = [distance(v, c) for c in centroids]
            cluster_id = dists.index(min(dists))
            clusters[cluster_id].append(i)

        # update
        new_centroids = []

        for cluster in clusters:
            if not cluster:
                new_centroids.append([0.0] * len(FEATURE_KEYS))
                continue

            mean_vec = []
            for dim in range(len(FEATURE_KEYS)):
                mean_vec.append(
                    sum(vectors[i][dim] for i in cluster) / len(cluster)
                )

            new_centroids.append(mean_vec)

        centroids = new_centroids

    return clusters, centroids, vectors


# =========================================================
# ■ ANALYZE CLUSTERS
# =========================================================
def analyze_clusters(logs: List[Dict], k: int = 3):

    clusters, centroids, vectors = cluster_logs(logs, k=k)

    results = []

    for cluster_id, indices in enumerate(clusters):

        if not indices:
            continue

        cluster_items = [logs[i] for i in indices]

        success_logs = [l for l in cluster_items if l.get("success")]
        fail_logs = [l for l in cluster_items if not l.get("success")]

        avg_roi = (
            sum(l.get("roi", 0) for l in cluster_items) / len(cluster_items)
            if cluster_items else 0
        )

        success_rate = (
            len(success_logs) / len(cluster_items)
            if cluster_items else 0
        )

        avg_features = {}
        for dim, key in enumerate(FEATURE_KEYS):
            avg_features[key] = (
                sum(vectors[i][dim] for i in indices) / len(indices)
            )

        feature_gap = {}

        for kf in FEATURE_KEYS:
            s = (
                sum(l["features"].get(kf, 0) for l in success_logs) / len(success_logs)
                if success_logs else 0
            )
            f = (
                sum(l["features"].get(kf, 0) for l in fail_logs) / len(fail_logs)
                if fail_logs else 0
            )
            feature_gap[kf] = s - f

        results.append({
            "cluster_id": cluster_id,
            "size": len(indices),
            "avg_roi": round(avg_roi, 4),
            "success_rate": round(success_rate, 4),
            "features": avg_features,
            "feature_gap": feature_gap,
            "sample": cluster_items[0] if cluster_items else {}
        })

    return results


# =========================================================
# ■ PRINT
# =========================================================
def print_clusters(results: List[Dict]):

    print("\n📊 ================= CLUSTERS =================")

    for c in results:
        print(f"\n🧠 Cluster {c['cluster_id']}")
        print(f"size: {c['size']}")
        print(f"avg_roi: {c['avg_roi']}")
        print(f"success_rate: {c['success_rate']}")

        print("features:")
        for k, v in c["features"].items():
            print(f"  {k}: {round(v, 3)}")


# =========================================================
# ■ FEEDBACK
# =========================================================
def feedback_to_decision_engine(results: List[Dict], decision_engine):

    if not results or decision_engine is None:
        return

    def cluster_score(c):
        return (c["avg_roi"] * 0.5) + (c["success_rate"] * 0.5)

    sorted_clusters = sorted(results, key=cluster_score, reverse=True)
    top = sorted_clusters[0]

    print("\n🔥 ===== CLUSTER FEEDBACK =====")
    print(f"top_cluster_id: {top['cluster_id']}")
    print(f"score: {cluster_score(top):.4f}")

    for k in FEATURE_KEYS:

        gap = top["feature_gap"].get(k, 0)

        if not hasattr(decision_engine, "weights"):
            continue

        if k not in decision_engine.weights:
            continue

        old = decision_engine.weights[k]
        adjustment = gap * 0.02
        new = old * 0.97 + adjustment
        new = max(0.01, min(0.8, new))

        decision_engine.weights[k] = new

    if hasattr(decision_engine, "debug_weights"):
        print("\n📊 UPDATED WEIGHTS")
        print(decision_engine.debug_weights())


# =========================================================
# ■ MAIN ENTRY
# =========================================================
def run_clustering(logs: List[Dict], decision_engine=None, k: int = 3):

    if not logs:
        return []

    results = analyze_clusters(logs, k=k)

    print_clusters(results)

    if decision_engine is not None:
        feedback_to_decision_engine(results, decision_engine)

    return results