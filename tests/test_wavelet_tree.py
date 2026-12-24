import random

import pytest

from wavelet_tree_impl import WaveletTree


def _brute_force_rank(sequence, symbol, index):
    return sequence[:index].count(symbol)


def _brute_force_select(sequence, symbol, occurrence):
    count = 0
    for i, value in enumerate(sequence):
        if value == symbol:
            count += 1
            if count == occurrence:
                return i
    return None


class TestWaveletTree:
    def test_access_recovers_every_original_symbol(self):
        sequence = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        tree = WaveletTree(sequence, alphabet_min=1, alphabet_max=9)
        for i, value in enumerate(sequence):
            assert tree.access(i) == value

    def test_rank_matches_a_brute_force_count(self):
        sequence = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        tree = WaveletTree(sequence, alphabet_min=1, alphabet_max=9)
        for symbol in range(1, 10):
            for index in range(len(sequence) + 1):
                assert tree.rank(symbol, index) == _brute_force_rank(sequence, symbol, index)

    def test_select_matches_a_brute_force_search(self):
        sequence = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        tree = WaveletTree(sequence, alphabet_min=1, alphabet_max=9)
        assert tree.select(5, 1) == 4
        assert tree.select(5, 2) == 8
        assert tree.select(5, 3) == 10

    def test_select_beyond_the_last_occurrence_raises(self):
        tree = WaveletTree([1, 2, 1], alphabet_min=1, alphabet_max=2)
        with pytest.raises(ValueError):
            tree.select(1, 3)

    def test_rank_of_a_symbol_outside_the_alphabet_is_zero(self):
        tree = WaveletTree([1, 2, 3], alphabet_min=1, alphabet_max=3)
        assert tree.rank(99, 3) == 0

    def test_access_out_of_bounds_raises(self):
        tree = WaveletTree([1, 2, 3], alphabet_min=1, alphabet_max=3)
        with pytest.raises(IndexError):
            tree.access(99)

    def test_rejects_a_symbol_outside_the_declared_alphabet_at_construction(self):
        with pytest.raises(ValueError):
            WaveletTree([1, 2, 99], alphabet_min=1, alphabet_max=3)

    def test_a_single_symbol_alphabet_works(self):
        tree = WaveletTree([7, 7, 7], alphabet_min=7, alphabet_max=7)
        assert tree.access(0) == 7
        assert tree.rank(7, 3) == 3
        assert tree.select(7, 2) == 1


class TestRandomStressAgainstBruteForce:
    def test_many_random_sequences_match_brute_force_access_rank_select(self):
        """The core correctness property: access, rank, and select
        must all match brute-force reference implementations,
        across many random sequences and alphabet sizes -
        exercising the recursive bitvector-based routing at every
        level of the tree."""
        rng = random.Random(1)
        for _ in range(20):
            alphabet_max = rng.randint(2, 10)
            length = rng.randint(1, 50)
            sequence = [rng.randint(1, alphabet_max) for _ in range(length)]
            tree = WaveletTree(sequence, alphabet_min=1, alphabet_max=alphabet_max)

            for i in range(length):
                assert tree.access(i) == sequence[i]

            for symbol in range(1, alphabet_max + 1):
                for index in range(length + 1):
                    assert tree.rank(symbol, index) == _brute_force_rank(
                        sequence, symbol, index
                    )

                occurrence = 1
                while True:
                    expected = _brute_force_select(sequence, symbol, occurrence)
                    if expected is None:
                        break
                    assert tree.select(symbol, occurrence) == expected
                    occurrence += 1
