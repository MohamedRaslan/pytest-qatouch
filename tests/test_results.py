"""Marker parsing and outcome mapping."""

from __future__ import annotations

import pytest

from pytest_qatouch.results import (
    MissingQatouchData,
    ResultCollector,
    WrongQatouchStatus,
    case_from_marker,
    normalise_case,
)


class FakeMarker:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.args = ()


@pytest.mark.parametrize(
    "value, expected",
    [(28, "TR0028"), ("28", "TR0028"), ("TR0028", "TR0028"), ("tr28", "TR0028")],
)
def test_case_codes_are_normalised(value, expected) -> None:
    assert normalise_case(value) == expected


def test_a_case_must_be_a_number() -> None:
    with pytest.raises(MissingQatouchData):
        normalise_case("checkout")
    with pytest.raises(MissingQatouchData):
        normalise_case("")


def test_the_marker_can_use_several_names() -> None:
    assert case_from_marker(FakeMarker(TR=28)) == "TR0028"
    assert case_from_marker(FakeMarker(case="TR0029")) == "TR0029"


def test_a_marker_without_a_case_is_an_error() -> None:
    with pytest.raises(MissingQatouchData):
        case_from_marker(FakeMarker())


def test_outcomes_map_to_qatouch_statuses() -> None:
    collector = ResultCollector()
    collector.add(1, "passed")
    collector.add(2, "failed")
    collector.add(3, "skipped")

    assert collector.results == [
        ("TR0001", "passed"),
        ("TR0002", "failed"),
        ("TR0003", "blocked"),
    ]


def test_an_unknown_outcome_is_rejected() -> None:
    with pytest.raises(WrongQatouchStatus):
        ResultCollector().add(1, "exploded")
