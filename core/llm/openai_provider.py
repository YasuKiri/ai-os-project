from openai import OpenAI


class OpenAIProvider:

    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)

    def generate(
        self,
        system_prompt,
        user_prompt,
        model="gpt-4o-mini",
        temperature=0.4
    ):

        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=temperature
        )

        return response.choices[0].message.content