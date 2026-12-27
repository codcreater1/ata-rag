"""The checks of the evaluation harness itself, on answers the live service gave."""

from eval.run_eval import _check


def test_turkish_capital_i_is_not_the_polish_word_i():
    # "İnsan".lower() is "i", a combining dot and "nsan"; a lone "i" is Polish for "and".
    answer = "Mimarlık programı 4 yıl sürmektedir ve toplam 240 ECTS; İnsan Mimar unvanı verilir."
    assert _check({"checks": {"lang": "tr"}}, {"answer": answer, "answered": True}) == []


def test_refusal_with_only_help_you_is_recognised():
    answer = "I can only help you with questions about studying at Akademia Techniczno-Artystyczna."
    assert _check({"checks": {"refused": True}}, {"answer": answer, "answered": True}) == []
