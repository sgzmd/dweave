from app.core.processor import TextProcessor
from razdel import tokenize
import inspect

# Monkeypatch inspect.getargspec for pymorphy2 (removed in Python 3.11+)
if not hasattr(inspect, 'getargspec'):
    def getargspec(func):
        spec = inspect.getfullargspec(func)
        return (spec.args, spec.varargs, spec.varkw, spec.defaults)
    inspect.getargspec = getargspec

import pymorphy2

class NounCapitalizer(TextProcessor):
    def __init__(self):
        self.morph = pymorphy2.MorphAnalyzer()

    def process(self, text: str) -> str:
        if not text:
            return ""

        tokens = list(tokenize(text))
        result = []
        last_pos = 0

        for token in tokens:
            # Append text between previous token and current token (whitespace, punctuation not tokenized?)
            # razdel handles punctuation as tokens usually. But whitespace is skipped.
            result.append(text[last_pos:token.start])
            
            word = token.text
            parsed = self.morph.parse(word)[0]
            
            # Check if it is a noun
            if 'NOUN' in parsed.tag:
                normal_form = parsed.normal_form
                replacement = f"{word.upper()} ({normal_form})"
                result.append(replacement)
            else:
                result.append(word)
                
            last_pos = token.stop
            
        result.append(text[last_pos:])
        return "".join(result)
