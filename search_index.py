
import re
from collections import Counter


class SearchIndex:
    """Инвертированный индекс для поиска по документам.

    Словарь index хранит множества ID для каждого слова.
    Словарь documents хранит частоты слов по документам,
    что позволяет удалять и заменять записи без обхода
    всего индекса.
    """

    def __init__(self):
        self.index = {}
        self.documents = {}
        self.counts = Counter()

    @staticmethod
    def _words(text):
        return re.findall(r"\w+", text.lower())

    def add(self, doc_id, text):
        if doc_id in self.documents:
            self.remove(doc_id)

        words = self._words(text)
        word_counts = Counter(words)
        self.documents[doc_id] = word_counts

        for word, count in word_counts.items():
            self.index.setdefault(word, set()).add(doc_id)
            self.counts[word] += count

    def remove(self, doc_id):
        if doc_id not in self.documents:
            raise KeyError(doc_id)

        for word, count in self.documents.pop(doc_id).items():
            ids = self.index[word]
            ids.remove(doc_id)

            if not ids:
                del self.index[word]

            self.counts[word] -= count

            if self.counts[word] == 0:
                del self.counts[word]

    def search_all(self, *words):
        if not words:
            return set()

        sets = [
            self.index.get(word.lower(), set())
            for word in words
        ]

        return set.intersection(*sets)

    def search_any(self, *words):
        result = set()

        for word in words:
            result.update(self.index.get(word.lower(), set()))

        return result

    def top_words(self, n):
        return sorted(
            self.counts.items(),
            key=lambda pair: (-pair[1], pair[0])
        )[:n]
    
    # 3*: ранжированный поиск

    def search_ranked(self, query, limit=10):
        query_words = self._words(query)
        scores = {}

        for word in query_words:
            for doc_id in self.index.get(word, set()):
                frequency = self.documents[doc_id][word]
                scores[doc_id] = scores.get(doc_id, 0) + frequency

        ranked = sorted(
            scores,
            key=lambda doc_id: (-scores[doc_id], doc_id)
        )

        return ranked[:limit]

if __name__ == "__main__":
    idx = SearchIndex()

    idx.add(1, "Python is a programming language.")
    idx.add(2, "A dict is a hash table; a set is a hash table too!")
    idx.add(3, "Python dict and set are fast.")

    assert idx.search_all("python") == {1, 3}
    assert idx.search_all("dict", "set") == {2, 3}
    assert idx.search_all("python", "hash") == set()
    assert idx.search_any("language", "fast") == {1, 3}
    assert idx.search_all("PYTHON") == {1, 3}
    assert idx.search_all("nothing") == set()

    assert idx.top_words(2) == [("a", 5), ("is", 3)]

    idx.remove(1)
    assert idx.search_all("python") == {3}
    assert idx.search_any("language", "programming") == set()

    idx.add(3, "Totally new text")
    assert idx.search_all("python") == set()
    assert idx.search_all("new") == {3}

    print("Все тесты пройдены")

    # Тесты задания 3*

    ranked_index = SearchIndex()

    ranked_index.add(1, "Python Python data")
    ranked_index.add(2, "Python data data data")
    ranked_index.add(3, "Python analysis")

    assert ranked_index.search_ranked("python data") == [2, 1, 3]
    assert ranked_index.search_ranked("python", 2) == [1, 2]
    assert ranked_index.search_ranked("unknown") == []

    print("3*: тесты пройдены")
