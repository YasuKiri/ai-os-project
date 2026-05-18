# core/cluster/cluster_intelligence.py

from core.cluster.cluster_market_explorer import ClusterMarketExplorer
from core.cluster.cluster_market_filter import ClusterMarketFilter
from core.cluster.cluster_persona_engine import ClusterPersonaEngine


class ClusterIntelligence:

    def __init__(self):

        # =====================================================
        # ■ 4層構造AI
        # =====================================================
        self.explorer = ClusterMarketExplorer()
        self.filter = ClusterMarketFilter()
        self.persona = ClusterPersonaEngine()

        self.current_cluster = 0

    # =========================================================
    # ■ cluster切替
    # =========================================================
    def set_cluster(self, cluster_id: int):
        self.current_cluster = cluster_id
        self.persona.set_cluster(cluster_id)

    # =========================================================
    # ■ MAIN PIPELINE（統合核）
    # =========================================================
    def process(self, raw_market_posts, logs):

        cluster_id = self.current_cluster

        # =====================================================
        # ① EXPLORER（探索戦略）
        # =====================================================
        explorer_strategy = self.explorer.get(cluster_id)

        # ※現状はログベース疑似探索（後で外部API接続可能）
        expanded_posts = self._expand_market(raw_market_posts, explorer_strategy)

        # =====================================================
        # ② FILTER（ノイズ除去）
        # =====================================================
        filtered_posts = self.filter.apply(
            expanded_posts,
            logs
        )

        # =====================================================
        # ③ PERSONA（意味変換）
        # =====================================================
        transformed_posts = self.persona.transform(
            cluster_id,
            filtered_posts
        )

        return transformed_posts

    # =========================================================
    # ■ 擬似探索拡張（重要）
    # =========================================================
    def _expand_market(self, posts, strategy):

        query_bias = strategy.get("query_bias", [])

        expanded = []

        for p in posts:
            p = dict(p)

            # clusterの視点でスコア補正
            weights = strategy.get("ranking_weights", {})

            for k, w in weights.items():
                if k in p:
                    p[k] = float(p.get(k, 0.5)) * (1.0 + w * 0.1)

            # exploration meta
            p["query_bias"] = query_bias
            p["cluster_exploration"] = True

            expanded.append(p)

        return expanded