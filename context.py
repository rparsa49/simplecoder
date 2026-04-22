import litellm 

class ContextManager:
    def __init__(self, keep_last_k=5, summary_threshold=15):
        self.keep_last_k = keep_last_k
        self.summary_threshold = summary_threshold
        
    def manage(self, messages, model):
        if len(messages) <= self.summary_threshold:
            return messages

        system_prompt = messages[0]
        recent_messages = messages[-self.keep_last_k:]
        to_summarize = messages[1:-self.keep_last_k]
        
        summary_text = self._generate_summary(to_summarize, model)
        
        new_history = [
            system_prompt,
            {"role": "assistant", "content": f"Summary of previous context: {summary_text}"},
            *recent_messages
        ]
        return new_history
    
    def _generate_summary(self, messages, model):
        summary_prompt = "Summarize the following technical discussion and code changes concisely:"
        content_to_summarize = "\n".join([f"{m['role']}: {m['content']}" for m in messages])

        response = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": f"{summary_prompt}\n\n{content_to_summarize}"}]
        )
        return response.choices[0].message.content
