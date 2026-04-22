import litellm
import json

class Planner:
    def plan(self, task: str, model: str):
        """Decomposes a complex task into a JSON list of subtasks."""
        prompt = (
            f"You are a technical project manager. Break down the following coding task "
            f"into a clear, step-by-step implementation plan.\n"
            f"Task: {task}\n\n"
            f"Return ONLY a JSON object in this format: {{\"plan\": [\"step 1\", \"step 2\"]}}"
        )

        response = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        try:
            data = json.loads(response.choices[0].message.content)
            return data.get("plan", [task])
        except:
            return [task]
