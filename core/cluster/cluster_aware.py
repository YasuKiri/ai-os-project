from typing import List, Dict
from core.learning_cluster import run_clustering, to_vector, distance, FEATURE_KEYS


class ClusterAwareDecision:

    def __init__(self):

        self.clusters = []
        self.centroids = []
        self.vectors = []

        # clusterごとの特徴バイアス
        self.cluster_bias = {}

        # ★追加：cluster重要度（意思決定強化用）
        self.cluster_importance = {}

    # =========================================================
    # ■ 学習（ログ → クラスタ構造）
    # =========================================================
    def fit(self, logs: List[Dict]):

        if len(logs) < 10:
            return

        clusters, centroids, vectors = run_clustering(logs, k=3)

        self.clusters = clusters
        self.centroids = centroids
        self.vectors = vectors

        self._build_cluster_bias(logs, clusters)
        self._build_cluster_importance(logs, clusters)

    # =========================================================
    # ■ cluster bias構築
    # =========================================================
    def _build_cluster_bias(self, logs, clusters):

        self.cluster_bias = {}

        for i, indices in enumerate(clusters):

            if not indices:
                continue

            cluster_logs = [logs[j] for j in indices]

            success = [l for l in cluster_logs if l.get("success")]
            fail = [l for l in cluster_logs if not l.get("success")]

            if len(success) < 2 or len(fail) < 2:
                continue

            bias = {}

            for k in FEATURE_KEYS:
                s = sum(l["features"][k] for l in success) / len(success)
                f = sum(l["features"][k] for l in fail) / len(fail)

                bias[k] = s - f

            self.cluster_bias[i] = bias

    # =========================================================
    # ■ ★追加：cluster重要度学習
    # =========================================================
    def _build_cluster_importance(self, logs, clusters):

        self.cluster_importance = {}

        for i, indices in enumerate(clusters):

            if not indices:
                continue

            cluster_logs = [logs[j] for j in indices]

            success_rate = sum(1 for l in cluster_logs if l.get("success")) / len(cluster_logs)
            avg_roi = sum(l.get("roi", 0) for l in cluster_logs) / len(cluster_logs)

            # ★clusterの価値スコア
            importance = success_rate * 0.7 + avg_roi * 0.3

            self.cluster_importance[i] = importance

    # =========================================================
    # ■ cluster判定
    # =========================================================
    def _find_cluster(self, features: Dict):

        v = to_vector(features)

        best_i = 0
        best_d = float("inf")

        for i, c in enumerate(self.centroids):
            d = distance(v, c)
            if d < best_d:
                best_d = d
                best_i = i

        return best_i

    # =========================================================
    # ■ スコア補正（意思決定コア）
    # =========================================================
    def apply(self, features: Dict, base_score: float) -> float:

        if not self.centroids:
            return base_score

        cluster_id = self._find_cluster(features)

        bias = self.cluster_bias.get(cluster_id, {})
        importance = self.cluster_importance.get(cluster_id, 0.5)

        correction = 0.0

        for k in FEATURE_KEYS:
            correction += features.get(k, 0) * bias.get(k, 0)

        # ★cluster重要度を掛ける（ここが進化ポイント）
        correction *= (0.5 + importance)

        # 安定化（暴走防止）
        correction = max(-0.3, min(0.3, correction))

        return base_score + correction

    # =========================================================
    # ■ cluster情報（外部利用用）
    # =========================================================
    def get_cluster_profile(self):

        return {
            "bias": self.cluster_bias,
            "importance": self.cluster_importance,
            "num_clusters": len(self.cluster_bias)
        }

    # =========================================================
    # ■ debug
    # =========================================================
    def debug(self):

        return {
            "clusters": len(self.cluster_bias),
            "bias": self.cluster_bias,
            "importance": self.cluster_importance
        }