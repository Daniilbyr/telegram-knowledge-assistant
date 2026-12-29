"""Answer generation with an optional chat-completions provider."""

import asyncio
import json
import os
from urllib.request import Request, urlopen

from .retrieval import KnowledgeBase


class AnswerService:
    def __init__(self, knowledge: KnowledgeBase):
        self.knowledge = knowledge

    async def answer(self, question: str) -> str | None:
        matches = self.knowledge.search(question)
        if not matches:
            return None
        context = "\n\n".join(f"[{m.article.id}] {m.article.title}\n{m.article.text}" for m in matches)
        endpoint = os.getenv("LLM_CHAT_URL", "")
        if not endpoint:
            return "\n\n".join(f"{m.article.title}\n{m.article.text}" for m in matches)
        try:
            return await asyncio.to_thread(self._generate, endpoint, question, context)
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            return None

    @staticmethod
    def _generate(endpoint: str, question: str, context: str) -> str:
        payload = {
            "model": os.environ["LLM_MODEL"],
            "messages": [
                {"role": "system", "content": "Отвечай по предоставленной базе знаний. Если ответа нет, предложи обратиться к оператору."},
                {"role": "user", "content": f"База знаний:\n{context}\n\nВопрос: {question}"},
            ],
        }
        headers = {"Content-Type": "application/json"}
        if os.getenv("LLM_API_KEY"):
            headers["Authorization"] = "Bearer " + os.environ["LLM_API_KEY"]
        request = Request(endpoint, json.dumps(payload).encode(), headers, method="POST")
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
        return result["choices"][0]["message"]["content"].strip()
