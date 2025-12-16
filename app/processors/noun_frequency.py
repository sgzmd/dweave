from app.core.processor import TextProcessor
from razdel import tokenize
import inspect

# Monkeypatch inspect.getargspec for pymorphy2 (removed in Python 3.11+)
if not hasattr(inspect, "getargspec"):

    def getargspec(func):
        spec = inspect.getfullargspec(func)
        return (spec.args, spec.varargs, spec.varkw, spec.defaults)

    inspect.getargspec = getargspec

import pymorphy2
from collections import Counter


class NounFrequencyProcessor(TextProcessor):
    def __init__(self, top_n: str = "100"):
        """
        Args:
            top_n: Number of top frequent nouns to print on finish. Passed as string from CLI.
        """
        self.morph = pymorphy2.MorphAnalyzer()
        self.counts = Counter()
        try:
            self.top_n = int(top_n)
        except ValueError:
            self.top_n = 100

    def process(self, text: str) -> str:
        if not text:
            return ""

        tokens = tokenize(text)
        for token in tokens:
            word = token.text
            parsed = self.morph.parse(word)[0]

            # Check if it is a noun
            if "NOUN" in parsed.tag:
                normal_form = parsed.normal_form
                self.counts[normal_form] += 1

        return text

    def finish(self) -> None:
        total_nouns = sum(self.counts.values())
        if total_nouns == 0:
            print("No nouns found.")
            return

        print("Noun,Count,Frequency (bps)")

        # Get top N items
        most_common = self.counts.most_common(self.top_n)

        for noun, count in most_common:
            bps = (count / total_nouns) * 10000
            print(f"{noun},{count},{bps:.2f}")
