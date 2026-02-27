import requests
import re
import json



class BaseModelAdapter:
    def generate(self, messages, tools, system_prompt):
        raise NotImplementedError

    def extract_text(self, response):
        raise NotImplementedError

    def extract_tool_calls(self, response):
        raise NotImplementedError


class OllamaDeepSeekAdapter(BaseModelAdapter):
    def __init__(self, model_name="deepseek-coder:6.7b"):
        self.model_name = model_name
        self.url = "http://localhost:11434/api/chat"

    def _convert_messages(self, messages):
        converted = []

        for msg in messages:
            role = msg.role
            content_text = ""

            for part in msg.parts:
                if part.text:
                    content_text += part.text
                elif part.function_response:
                    # feed tool result back into model
                    content_text += json.dumps(part.function_response.response)

            converted.append({
                "role": role,
                "content": content_text
            })

        return converted

    def generate(self, messages, tools, system_prompt):
        converted_messages = self._convert_messages(messages)

        converted_messages.insert(0, {
            "role": "system",
            "content": system_prompt
        })

        payload = {
            "model": self.model_name,
            "messages": converted_messages,
            "stream": False
        }

        response = requests.post(self.url, json=payload)
        return response.json()

    def extract_text(self, response):
        return response["message"]["content"]

    def extract_tool_calls(self, response):
        content = response["message"]["content"]

        # Try parsing whole content first
        try:
            parsed = json.loads(content)
            if isinstance(parsed, dict) and "function_call" in parsed:
                return [parsed["function_call"]]
        except:
            pass

        # If full parse fails, find the largest JSON block
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
                if isinstance(parsed, dict) and "function_call" in parsed:
                    return [parsed["function_call"]]
            except:
                pass

        return []