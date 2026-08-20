import pytest
from core.memory.fact_parser import fact_parser


def test_fact_parser():
    facts = fact_parser.parse_memory()
    assert isinstance(facts, list)
    assert len(facts) > 0


def test_canonical_memory_contains_no_duplicate_facts():
    """
    Verify that all markdown files in the canonical memory directory yield 100% unique facts
    with zero duplication across categories, fields, and values.
    """
    facts = fact_parser.parse_memory()

    seen = set()
    duplicates = []

    for fact in facts:
        key = (
            fact["category"].lower(),
            fact["field"].lower(),
            fact["value"].lower(),
        )
        if key in seen:
            duplicates.append(key)
        seen.add(key)

    assert duplicates == [], f"Found duplicate facts in canonical memory: {duplicates}"

    # Verify preserved facts are present
    field_values = {(f["field"].lower(), f["value"].lower()) for f in facts}
    assert ("name", "kunal") in field_values
    assert ("birthday", "5th october") in field_values
    assert ("favorite editor", "vs code") in field_values
    assert ("favorite programming language", "python") in field_values
    assert any("dark mode" in v for k, v in field_values)