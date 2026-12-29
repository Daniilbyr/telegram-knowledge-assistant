import unittest

from assistant_bot.retrieval import Article, KnowledgeBase


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.kb = KnowledgeBase([
            Article("hours", "Часы работы", "Работаем по будням"),
            Article("booking", "Запись", "Запись на консультацию"),
        ])

    def test_ranks_relevant_article(self):
        self.assertEqual(self.kb.search("Запись на консультацию")[0].article.id, "booking")

    def test_case_insensitive(self):
        self.assertEqual(self.kb.search("ЧАСЫ")[0].article.id, "hours")

    def test_no_match(self):
        self.assertEqual(self.kb.search("xyz"), [])

    def test_limit(self):
        self.assertEqual(self.kb.search("Запись", limit=0), [])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            KnowledgeBase([Article("x", "A", "B"), Article("x", "C", "D")])


if __name__ == "__main__":
    unittest.main()
