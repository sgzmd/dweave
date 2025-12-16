from app.processors.noun_capitalizer import NounCapitalizer


def test_noun_capitalizer_basic():
    processor = NounCapitalizer()
    text = "кошка сидела"
    # кошка -> КОШКА (кошка)
    # сидела -> verb, unchanged
    expected = "КОШКА (кошка) сидела"
    assert processor.process(text) == expected


def test_noun_capitalizer_complex():
    processor = NounCapitalizer()
    text = "мама чистила раму"
    # мама -> noun -> МАМА (мама)
    # чистила -> verb -> unchanged
    # раму -> noun -> РАМУ (рама)
    expected = "МАМА (мама) чистила РАМУ (рама)"
    assert processor.process(text) == expected


def test_noun_capitalizer_punctuation():
    processor = NounCapitalizer()
    text = "Привет, мир!"
    # Привет -> noun -> ПРИВЕТ (привет)
    # , -> punct
    # мир -> noun -> МИР (мир)
    # ! -> punct
    expected = "ПРИВЕТ (привет), МИР (мир)!"
    assert processor.process(text) == expected


def test_noun_capitalizer_no_nouns():
    processor = NounCapitalizer()
    text = "бегать быстро"
    expected = "бегать быстро"
    assert processor.process(text) == expected
