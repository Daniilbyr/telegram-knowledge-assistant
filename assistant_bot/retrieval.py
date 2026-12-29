"""Small, deterministic lexical retriever for a JSON knowledge base."""

from collections import Counter
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re


def tokenize(text: str) -> list[str]:
    return re.findall(r"[\w]+", text.casefold(), flags=re.UNICODE)


@dataclass(frozen=True)
class Article:
    id: str
    title: str
    text: str


@dataclass(frozen=True)
class Match:
    article: Article
    score: float


class KnowledgeBase:
    def __init__(self, articles: list[Article]):
        if len({article.id for article in articles}) != len(articles):
            raise ValueError("Article IDs must be unique")
        self.articles = articles
        self._terms = [Counter(tokenize(a.title + " " + a.text)) for a in articles]
        self._idf = {
            term: math.log((len(articles) + 1) / (1 + sum(term in doc for doc in self._terms))) + 1
            for term in set().union(*(set(doc) for doc in self._terms))
        }

    @classmethod
    def load(cls, path: Path) -> "KnowledgeBase":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Knowledge base must be a JSON array")
        articles = []
        for item in data:
            if not isinstance(item, dict) or any(
                not isinstance(item.get(key), str) or not item[key].strip()
                for key in ("id", "title", "text")
            ):
                raise ValueError("Each article needs a non-empty id, title and text")
            articles.append(Article(item["id"], item["title"], item["text"]))
        return cls(articles)

    def search(self, query: str, limit: int = 3) -> list[Match]:
        if limit <= 0:
            return []
        terms = set(tokenize(query))
        matches = []
        for article, counts in zip(self.articles, self._terms):
            score = sum(self._idf.get(term, 0) * (1 + math.log(counts[term]))
                        for term in terms if counts[term])
            if score > 0:
                matches.append(Match(article, score))
        return sorted(matches, key=lambda m: (-m.score, m.article.id))[:limit]
