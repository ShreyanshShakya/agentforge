import pytest
from solution import find_missing_ranges

def test_empty_nums():
    assert find_missing_ranges([], 1, 5) == [[1, 5]]

def test_full_range():
    assert find_missing_ranges([1, 2, 3, 4, 5], 1, 5) == []

def test_missing_middle():
    assert find_missing_ranges([1, 3, 5], 1, 5) == [[2, 2], [4, 4]]

def test_missing_start():
    assert find_missing_ranges([2, 3, 4, 5], 1, 5) == [[1, 1]]

def test_missing_end():
    assert find_missing_ranges([1, 2, 3, 4], 1, 5) == [[5, 5]]