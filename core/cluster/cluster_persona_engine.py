from core.decision.engine import DecisionEngine
from core.cluster.cluster_prompt_strategy import CLUSTER_PROMPTS


class ClusterPersonaEngine:

    def __init__(self):

        # =====================================================
        # ■ clusterごとの独立意思決定AI
        # =====================================================
        self.engines = {
            0: DecisionEngine(),  # 安定・SaaS型
            1: DecisionEngine(),  # 攻撃・バズ型
            2: DecisionEngine()   # 即金・ROI型
        }

        # =====================================================
        # ■ cluster人格プロンプト（思考OS）
        # =====================================================
        self.prompts = CLUSTER_PROMPTS

        # =====================================================
        # ■ 現在の思考クラスタ
        # =====================================================
        self.current_cluster = 0

        # =====================================================
        # ■ cluster別メタ状態（学習補助）
        # =====================================================
        self.cluster_state = {
            0: {"last_score": 0.0, "updated": 0, "success_rate": 0.0},
            1: {"last_score": 0.0, "updated": 0, "success_rate": 0.0},
            2: {"last_score": 0.0, "updated": 0, "success_rate": 0.0}
        }

    # =========================================================
    # ■ cluster切替（人格スイッチ）
    # =========================================================
    def set_cluster(self, cluster_id: int):
        self.current_cluster = cluster_id

    # =========================================================
    # ■ prompt取得
    # =========================================================
    def get_prompt(self, cluster_id: int):
        return self.prompts.get(cluster_id, {}).get("system_prompt", "")

    # =========================================================
    # ■ scoring bias取得
    # =========================================================
    def get_bias(self, cluster_id: int):
        return self.prompts.get(cluster_id, {}).get("scoring_bias", {})

    # =========================================================
    # ■ market人格フィルター（コア）
    # =========================================================
    def transform(self, cluster_id: int, market_posts: list):

        prompt = self.get_prompt(cluster_id)
        bias = self.get_bias(cluster_id)

        transformed = []

        for p in market_posts:
            p = dict(p)

            # =================================================
            # ■ 共通正規化（安定化）
            # =================================================
            for k in ["pain", "money", "urgency", "clarity", "competition", "execution_cost"]:
                p[k] = float(p.get(k, 0.5))

            # =================================================
            # ■ cluster bias適用（人格歪み）
            # =================================================
            for k, w in bias.items():
                if k in p:
                    p[k] = p[k] * (1.0 + w * 0.2)

            # =================================================
            # ■ cluster別ドメイン補正（戦略差）
            # =================================================
            if cluster_id == 0:
                # 安定：競争を嫌い、明確性重視
                p["competition"] *= 0.85
                p["clarity"] *= 1.10
                p["execution_cost"] *= 0.95

            elif cluster_id == 1:
                # 攻撃：痛み・緊急性重視
                p["pain"] *= 1.15
                p["urgency"] *= 1.20
                p["money"] *= 1.05

            elif cluster_id == 2:
                # 即金：収益性と実行速度
                p["money"] *= 1.25
                p["execution_cost"] *= 0.75
                p["urgency"] *= 1.10

            # =================================================
            # ■ 安全クリップ（暴走防止）
            # =================================================
            for k in ["pain", "money", "urgency", "clarity", "competition", "execution_cost"]:
                p[k] = max(0.0, min(1.0, p[k]))

            # =================================================
            # ■ trace情報（デバッグ・学習用）
            # =================================================
            p["cluster_id"] = cluster_id
            p["system_prompt"] = prompt

            transformed.append(p)

        return transformed

    # =========================================================
    # ■ decision（人格ごとに判断）
    # =========================================================
    def decide(self, candidates):
        engine = self.engines.get(self.current_cluster)
        return engine.decide(candidates)

    # =========================================================
    # ■ learning（人格別学習）
    # =========================================================
    def update_weights(self, logs):
        engine = self.engines.get(self.current_cluster)
        if engine:
            engine.update_weights(logs)

            # メタ更新（学習量トラッキング）
            self.cluster_state[self.current_cluster]["updated"] = len(logs)

            # success_rate簡易更新（後で強化可能）
            if logs:
                success_rate = sum(1 for l in logs if l.get("success")) / len(logs)
                self.cluster_state[self.current_cluster]["success_rate"] = success_rate

    # =========================================================
    # ■ debug（weights）
    # =========================================================
    def debug(self):
        return {
            cid: engine.debug_weights()
            for cid, engine in self.engines.items()
        }

    # =========================================================
    # ■ debug strategy（完全可視化）
    # =========================================================
    def debug_strategy(self):

        return {
            cid: {
                "prompt": self.get_prompt(cid),
                "bias": self.get_bias(cid),
                "weights": self.engines[cid].debug_weights(),
                "state": self.cluster_state[cid]
            }
            for cid in self.engines
        }

    # =========================================================
    # ■ 現在cluster取得
    # =========================================================
    def get_current_cluster(self):
        return self.current_cluster