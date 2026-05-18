import json
import os


class DecisionWeights:

    def __init__(self, path="memory/decision_weights.json"):

        self.path = path

        if not os.path.exists(path):
            self.weights = {
                "pain": 1.0,
                "money": 1.0,
                "urgency": 1.0,
                "clarity": 1.0,
                "competition": -1.0,
                "execution_cost": -1.0
            }
            self._save()
        else:
            self._load()


    def _load(self):
        with open(self.path, "r") as f:
            self.weights = json.load(f)


    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self.weights, f, indent=2)


    def score(self, candidate):
        return (
            candidate.pain * self.weights["pain"] +
            candidate.money * self.weights["money"] +
            candidate.urgency * self.weights["urgency"] +
            candidate.clarity * self.weights["clarity"] +
            candidate.competition * self.weights["competition"] +
            candidate.execution_cost * self.weights["execution_cost"]
        )


    def update(self, logs):
        """
        logs = learning.json
        """

        if len(logs) < 10:
            return

        # 成功・失敗で傾向を見る
        for k in self.weights.keys():

            success = [l for l in logs if l.get("evaluation") == "success"]
            fail = [l for l in logs if l.get("evaluation") != "success"]

            if not success or not fail:
                continue

            # 成功したものの特徴を強める
            success_avg = sum([
                getattr(l["decision"], k, 0)
                if isinstance(l.get("decision"), dict) else 0
                for l in success
            ]) / len(success)

            fail_avg = sum([
                getattr(l["decision"], k, 0)
                if isinstance(l.get("decision"), dict) else 0
                for l in fail
            ]) / len(fail)

            diff = success_avg - fail_avg

            # 少しずつ更新（重要）
            self.weights[k] += diff * 0.01

        self._save()