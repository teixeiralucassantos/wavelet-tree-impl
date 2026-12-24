"""A wavelet tree - built from scratch - for `access`, `rank`,
and `select` queries over a sequence drawn from a limited integer
alphabet `[alphabet_min, alphabet_max]`.

The tree recursively splits the alphabet range in half: at each
node, every symbol in the current subsequence that falls in the
lower half contributes a `0` to that node's bitvector and is
routed to the left child, every symbol in the upper half
contributes a `1` and is routed to the right child. A leaf is
reached once the alphabet range narrows to a single symbol. Rank
and select queries are answered by repeatedly consulting a node's
bitvector to decide which half the answer lives in and translating
the position accordingly - this is what lets a wavelet tree answer
"how many times does symbol `c` occur in the first `i` positions"
in O(log(alphabet size)) steps, without ever storing a separate
list per symbol.
"""

from __future__ import annotations

__all__ = ["WaveletTree"]


class _Node:
    __slots__ = ("alphabet_min", "alphabet_max", "bitvector", "prefix_ones", "left", "right")

    def __init__(self, alphabet_min: int, alphabet_max: int, sequence: list[int]) -> None:
        self.alphabet_min = alphabet_min
        self.alphabet_max = alphabet_max

        if alphabet_min == alphabet_max:
            self.bitvector: list[int] = []
            self.prefix_ones: list[int] = [0]
            self.left: "_Node | None" = None
            self.right: "_Node | None" = None
            return

        midpoint = (alphabet_min + alphabet_max) // 2
        bitvector = [0 if symbol <= midpoint else 1 for symbol in sequence]
        self.bitvector = bitvector

        prefix_ones = [0] * (len(bitvector) + 1)
        for i, bit in enumerate(bitvector):
            prefix_ones[i + 1] = prefix_ones[i] + bit
        self.prefix_ones = prefix_ones

        left_sequence = [symbol for symbol in sequence if symbol <= midpoint]
        right_sequence = [symbol for symbol in sequence if symbol > midpoint]

        self.left = _Node(alphabet_min, midpoint, left_sequence)
        self.right = _Node(midpoint + 1, alphabet_max, right_sequence)

    def _rank0(self, position: int) -> int:
        return position - self.prefix_ones[position]

    def _rank1(self, position: int) -> int:
        return self.prefix_ones[position]


class WaveletTree:
    """A wavelet tree over `sequence`, whose symbols must all lie
    within `[alphabet_min, alphabet_max]`."""

    def __init__(self, sequence: list[int], alphabet_min: int, alphabet_max: int) -> None:
        if alphabet_min > alphabet_max:
            raise ValueError("alphabet_min must be <= alphabet_max")
        for symbol in sequence:
            if not (alphabet_min <= symbol <= alphabet_max):
                raise ValueError(f"symbol {symbol} is outside the alphabet range")

        self._length = len(sequence)
        self._root = _Node(alphabet_min, alphabet_max, list(sequence))

    def __len__(self) -> int:
        return self._length

    def access(self, index: int) -> int:
        """Returns the symbol at `index` (0-indexed)."""
        if not (0 <= index < self._length):
            raise IndexError(f"index {index} is out of bounds")

        node = self._root
        while node.left is not None:
            bit = node.bitvector[index]
            if bit == 0:
                index = node._rank0(index)
                node = node.left
            else:
                index = node._rank1(index)
                node = node.right

        return node.alphabet_min

    def rank(self, symbol: int, index: int) -> int:
        """Returns how many times `symbol` occurs in the first
        `index` positions (0-indexed, exclusive of `index`
        itself)."""
        if not (0 <= index <= self._length):
            raise IndexError(f"index {index} is out of bounds")

        node = self._root
        if not (node.alphabet_min <= symbol <= node.alphabet_max):
            return 0

        while node.left is not None:
            midpoint = (node.alphabet_min + node.alphabet_max) // 2
            if symbol <= midpoint:
                index = node._rank0(index)
                node = node.left
            else:
                index = node._rank1(index)
                node = node.right

        return index

    def select(self, symbol: int, occurrence: int) -> int:
        """Returns the 0-indexed position of the `occurrence`-th
        occurrence of `symbol` (1-indexed count: `occurrence=1` is
        the first occurrence). Raises `ValueError` if there are
        fewer than `occurrence` occurrences."""
        if occurrence < 1:
            raise ValueError("occurrence must be at least 1")

        node = self._root
        if not (node.alphabet_min <= symbol <= node.alphabet_max):
            raise ValueError(f"symbol {symbol} has no occurrences")

        path: list[tuple[_Node, int]] = []
        while node.left is not None:
            midpoint = (node.alphabet_min + node.alphabet_max) // 2
            if symbol <= midpoint:
                path.append((node, 0))
                node = node.left
            else:
                path.append((node, 1))
                node = node.right

        position = occurrence - 1

        for parent_node, bit in reversed(path):
            if bit == 0:
                count_of_zeros = position + 1
                found = None
                for i, b in enumerate(parent_node.bitvector):
                    if b == 0:
                        count_of_zeros -= 1
                        if count_of_zeros == 0:
                            found = i
                            break
                if found is None:
                    raise ValueError(f"symbol {symbol} has no occurrence number {occurrence}")
                position = found
            else:
                count_of_ones = position + 1
                found = None
                for i, b in enumerate(parent_node.bitvector):
                    if b == 1:
                        count_of_ones -= 1
                        if count_of_ones == 0:
                            found = i
                            break
                if found is None:
                    raise ValueError(f"symbol {symbol} has no occurrence number {occurrence}")
                position = found

        return position
