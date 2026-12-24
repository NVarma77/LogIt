"""The topic-suggestion eval. See the scores: pytest tests/test_eval.py -s"""

import pytest

from apps.accounts.services import register_user
from apps.search.evaluation import load_eval_set, report, run_cases, score, seed_topics

pytestmark = pytest.mark.django_db

# Measured scores for the trigram version (ADR 008). A change that drops below them fails;
# when a change improves them, raise these numbers in the same commit.
BASELINE = {"top1": 45 / 60, "top3": 46 / 60, "false_suggestion_rate": 8 / 20}


def test_every_expected_topic_is_in_the_eval_set() -> None:
    data = load_eval_set()
    for case in data["cases"]:
        if case["expected"] is not None:
            assert case["expected"] in data["topics"][case["category"]], case


def test_suggestions_meet_the_baseline() -> None:
    data = load_eval_set()
    owner = register_user(username="eval", email="eval@example.com", password="correct-horse-1")
    seed_topics(data["topics"], owner)

    results = run_cases(data["cases"])
    print("\n" + report(results))

    scores = score(results)
    assert scores["top1"] >= BASELINE["top1"]
    assert scores["top3"] >= BASELINE["top3"]
    assert scores["false_suggestion_rate"] <= BASELINE["false_suggestion_rate"]
