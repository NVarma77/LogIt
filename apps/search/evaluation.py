"""Offline eval for topic suggestions (README: Evaluation).

Seeds the eval set's topics as public lists, runs every case through suggest_topics, and scores:
- top-1 / top-3: the expected topic is the first / among the first 3 suggestions;
- false-suggestion rate: share of "new" cases (nothing should match) that got any suggestion.
"""

import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apps.accounts.models import User
from apps.catalog.models import Category, Topic
from apps.lists.models import List
from apps.search.services import suggest_topics

EVAL_SET = Path(__file__).with_name("eval_set.json")


@dataclass
class Result:
    kind: str
    query: str
    expected: str | None  # None: the right outcome is "create a new topic".
    suggested: list[str]


def load_eval_set() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(EVAL_SET.read_text())
    return data


def seed_topics(topics: dict[str, list[str]], owner: User) -> None:
    for category_name, names in topics.items():
        category = Category.objects.get(name=category_name)
        for name in names:
            topic = Topic.objects.create(name=name, category=category, created_by=owner)
            List.objects.create(owner=owner, topic=topic, visibility=List.Visibility.PUBLIC)


def run_cases(cases: list[dict[str, Any]]) -> list[Result]:
    return [
        Result(
            kind=case["kind"],
            query=case["query"],
            expected=case["expected"],
            suggested=[
                t.name
                for t in suggest_topics(case["query"], Category.objects.get(name=case["category"]))
            ],
        )
        for case in cases
    ]


def score(results: list[Result]) -> dict[str, float]:
    """Overall metrics, plus top-3 for each kind of match case."""
    matches = [r for r in results if r.expected is not None]
    new = [r for r in results if r.expected is None]
    scores = {
        "top1": sum(r.suggested[:1] == [r.expected] for r in matches) / len(matches),
        "top3": sum(r.expected in r.suggested[:3] for r in matches) / len(matches),
        "false_suggestion_rate": sum(bool(r.suggested) for r in new) / len(new),
    }
    by_kind: dict[str, list[Result]] = defaultdict(list)
    for r in matches:
        by_kind[r.kind].append(r)
    for kind, rs in by_kind.items():
        scores[f"top3_{kind}"] = sum(r.expected in r.suggested[:3] for r in rs) / len(rs)
    return scores


def report(results: list[Result]) -> str:
    lines = [f"{name:<22} {value:6.1%}" for name, value in score(results).items()]
    lines += ["", "Misses (expected -> suggested):"]
    for r in results:
        if (r.expected is None and r.suggested) or (
            r.expected is not None and r.expected not in r.suggested[:3]
        ):
            lines.append(f"  [{r.kind}] {r.query!r}: {r.expected} -> {r.suggested}")
    return "\n".join(lines)
