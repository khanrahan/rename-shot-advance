"""Tests for choosing and numbering the segments to rename."""

import datetime as dt

import pytest

from rename_shot_advance_model import (
    indices_to_rename,
    number_at,
    pattern_prepared,
    pattern_previewed,
)
from rename_shot_advance_token_store_output import TokenStoreOutput


def test_every_segment_is_renamed_by_default() -> None:
    assert indices_to_rename(['sh010', '', 'sh030'], False) == [0, 1, 2]


def test_skip_existing_leaves_out_named_shots() -> None:
    assert indices_to_rename(['sh010', '', 'sh030', ''], True) == [1, 3]


def test_blank_shot_name_counts_as_none() -> None:
    assert indices_to_rename(['  ', 'sh020'], True) == [0]


def test_nothing_left_to_rename() -> None:
    assert indices_to_rename(['sh010', 'sh020'], True) == []


@pytest.mark.parametrize(('index', 'expected'), [
    (0, 'sh010_<track>'), (2, 'sh030_<track>')])
def test_index_is_replaced_and_flame_tokens_are_not(
        index: int, expected: str) -> None:
    pattern = 'sh<index###@10+10>_<track>'
    assert pattern_prepared(pattern, index, dt.datetime.now()) == expected


def test_preview_writes_date_and_time_like_flame() -> None:
    store = TokenStoreOutput(now=dt.datetime(2026, 12, 25, 22, 46, 5))
    pattern = pattern_previewed('<date>_<time>_<hh>')
    assert store.resolve(pattern) == '2026_12_25_22h46_22'


def test_time_tokens_flame_lacks_are_replaced() -> None:
    now = dt.datetime(2026, 1, 2, 15, 4, 5)
    assert pattern_prepared('<HH>_<pp>_<PP>_<hh>_<mm>', 0, now) == '03_pm_PM_<hh>_<mm>'


@pytest.mark.parametrize(('frame', 'expected'), [
    (1, '1'), (10, '1'), (11, '2'), (25, ''), (30, '3'), (40, '')])
def test_number_at(frame: int, expected: str) -> None:
    # A gap from 21 to 29
    assert number_at([(1, 11), (11, 21), (30, 40)], frame) == expected
