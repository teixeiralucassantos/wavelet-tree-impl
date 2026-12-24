# wavelet-tree-impl

A wavelet tree - built entirely from scratch - for `access`,
`rank`, and `select` queries over a sequence drawn from a limited
integer alphabet.

## Decisions worth knowing

- **The alphabet range is recursively split in half at every
  node**: a symbol in the lower half contributes a `0` to that
  node's bitvector and is routed to the left child; a symbol in
  the upper half contributes a `1` and is routed to the right
  child. A leaf is reached once the range narrows to a single
  symbol - this is what lets the tree answer queries in
  O(log(alphabet size)) steps without ever storing a separate list
  per symbol.
- **`access`, `rank`, and `select` all work by repeatedly
  consulting a node's bitvector to decide which half the answer
  lives in**, translating the position via that node's prefix-
  ones count each time (`rank0`/`rank1` on the bitvector) before
  descending - the same bitvector that routes symbols during
  construction is reused to answer every later query.
- **`select` walks down to the target symbol's leaf first to
  record the path taken, then walks back up that same path**,
  converting the occurrence number at each level into the
  corresponding position one level up, finishing with the original
  sequence's index.
- **Bitvector `rank0`/`rank1` use a precomputed prefix-sum array**
  for O(1) lookup, but `select`'s own search for the k-th 0-bit or
  1-bit within a node's bitvector is a straightforward linear scan
  - a production wavelet tree would use a succinct rank/select
  bitvector structure for O(1) there too, which this project does
  not implement.

## Usage

```python
from wavelet_tree_impl import WaveletTree

dna = [1, 2, 3, 4, 1, 3, 2, 4, 3, 1, 3, 2]   # 1=A, 2=C, 3=G, 4=T
tree = WaveletTree(dna, alphabet_min=1, alphabet_max=4)

tree.rank(2, 8)     # how many C's (2) appear before position 8
tree.select(3, 3)   # the position of the 3rd G (3)
tree.access(5)       # the base at position 5
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a DNA-sequence-query
scenario, a single-symbol-alphabet edge case, out-of-range and
invalid-alphabet error cases, and 20 random sequences (varying
alphabet sizes) with exhaustive `rank` checks at every position
and `select` checks for every occurrence of every symbol, matched
against brute-force reference implementations.

- `test_many_random_sequences_match_brute_force_access_rank_select`
  is the strongest available correctness check - confirming all
  three operations agree with direct brute-force computation,
  across many random sequences and alphabet sizes, exercising the
  recursive bitvector routing at every level of the tree.

## Known limitations

- Uses plain Python lists for bitvectors, not a succinct bit-level
  representation - memory usage is far higher than a real wavelet
  tree's defining space-efficiency property, which this project
  does not attempt to achieve.
- `select`'s per-level search for the k-th occurrence of a bit
  value is a linear scan rather than O(1), as noted above.
- The alphabet must be a contiguous range of integers known at
  construction time; there is no support for building from an
  arbitrary unordered alphabet of other types.
