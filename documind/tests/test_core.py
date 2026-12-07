from documind.chunking import STRATEGIES, chunk
from documind.cli import recall
from documind.stores import rrf

def test_all_strategies_produce_chunks():
    for name in STRATEGIES:
        assert chunk(["# A\nOne sentence. Another sentence."], name)

def test_recall():
    assert recall(["The  Cat sat"], ["the cat", "dog"]) == 0.5

def test_rrf():
    assert rrf([[1, 2], [2, 3]])[0] == 2
