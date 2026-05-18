from core.decision.engine import DecisionEngine, BusinessCandidate

def main():
    engine = DecisionEngine()

    candidates = [
        BusinessCandidate(
            id="A",
            title="メルカリ価格AI",
            description="初心者向け価格自動提案",

            pain=0.9,
            money=0.8,
            urgency=0.7,
            clarity=0.8,

            competition=0.4,
            execution_cost=0.3
        ),
        BusinessCandidate(
            id="B",
            title="SNS自動投稿AI",
            description="投稿を自動生成",

            pain=0.6,
            money=0.7,
            urgency=0.5,
            clarity=0.6,

            competition=0.7,
            execution_cost=0.6
        )
    ]

    result = engine.decide(candidates)

    print("\n🧠 Decision Result")
    print("selected:", result.selected_id)
    print("why_now:", result.why_now)
    print("why_this:", result.why_this)
    print("risks:", result.risks)
    print("expected_roi:", result.expected_roi)
    print("confidence:", result.confidence)
    print("rejected:", result.rejected)


if __name__ == "__main__":
    main()