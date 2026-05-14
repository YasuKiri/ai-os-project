from openai import OpenAI


def analyze_opportunities(client: OpenAI, posts):
    if not posts:
        return "No market data"

    sample_text = "\n".join([
        f"- {p['title']}" for p in posts[:10]
    ])

    prompt = f"""
You are an expert startup researcher.

Your mission is to detect hidden business pain points.

From the overseas topics below:

1. What real human problem exists?
2. Who would pay to solve it?
3. Would this problem likely appear in Japan in the future?
4. How should it be localized for Japan?
5. Suggest ONE small AI business MVP.

Important:
Focus on paid problems, not technology itself.

Topics:
{sample_text}

Answer in Japanese.
"""

    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a practical business analyst."},
                {"role": "user", "content": prompt}
            ]
        )

        return res.choices[0].message.content

    except Exception as e:
        print("ANALYZER ERROR:", e)
        return "analysis failed"