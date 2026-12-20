[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/smxyxjh/fast-rle-encoder-1220/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/smxyxjh/fast-rle-encoder-1220/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

# Fastest Run-Length Encoder

Reads one line of lowercase letters from `/input/<id>.in` and writes its
run-length encoding to `/output/<id>.out` (for example `aaabbc` becomes
`a3b2c1`).

The encoder samples the run structure first, then picks one of three
strategies: slice-assignment interleaving with spliced long runs when
doubles are sparse, a run-end walk when runs are few, and a plain
per-letter loop otherwise. Neighbour equality is found with a
big-integer XOR of the input against itself shifted by one byte, so
the scanning happens in C rather than in a Python loop.
