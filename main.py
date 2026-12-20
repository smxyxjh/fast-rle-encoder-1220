"""Fastest run-length encoder for one line of lowercase letters.

Three encoders, picked by sampling the input, because the cheapest
method depends on the run structure:

* sparse doubles: interleave every letter with "1" using slice
  assignment (C speed), then splice in the few runs of length >= 2.
  Equal neighbours are located with a big-integer XOR of the input
  against itself shifted by one byte, so the scan runs in C.
* few runs: the same XOR marks every run end; walk only the ends.
* otherwise: a plain per-letter loop, which wins when runs are
  short and frequent and neither shortcut pays for itself.
"""

import os

# translate() tables over the XOR-diff bytes: a diff byte is 0 exactly
# where two neighbouring letters are equal.
EQ_TABLE = b"\x01" + b"\x00" * 255   # 0 -> 1, anything else -> 0
NE_TABLE = b"\x00" + b"\x01" * 255   # 0 -> 0, anything else -> 1


def diff_marks(data, table):
    """One mark byte per input byte, derived from neighbour equality.

    Byte i of the result comes from data[i] ^ data[i+1]; the final
    byte comes from data[-1] itself, which is a letter, never zero.
    """
    value = int.from_bytes(data, "little")
    diff = (value ^ (value >> 8)).to_bytes(len(data), "little")
    return diff.translate(table)


def encode_sparse_doubles(data):
    """Interleave letter+1 everywhere, then fix runs of length >= 2."""
    size = len(data)
    base = bytearray(size * 2)
    base[0::2] = data
    base[1::2] = b"1" * size
    marks = diff_marks(data, EQ_TABLE)
    find = marks.find
    start = find(b"\x01")
    if start < 0:
        # No run longer than one letter: the interleaving is final.
        return bytes(base)
    parts = []
    append = parts.append
    copied_up_to = 0
    while start >= 0:
        # marks[start:stop] are the equal-neighbour bytes inside this
        # run, so the run itself is data[start:stop + 1].
        stop = find(b"\x00", start)
        if stop < 0:
            stop = size - 1
        run_length = stop - start + 1
        append(base[copied_up_to:2 * start])
        append(data[start:start + 1] + b"%d" % run_length)
        copied_up_to = 2 * (start + run_length)
        start = find(b"\x01", stop)
    append(base[copied_up_to:])
    return b"".join(parts)


def encode_few_runs(data):
    """Walk run ends only; each find() scans a whole run in C."""
    marks = diff_marks(data, NE_TABLE)
    find = marks.find
    out = []
    append = out.append
    extend = out.extend
    start = 0
    end = find(b"\x01")
    while end >= 0:
        run_length = end - start + 1
        append(data[start])
        if run_length < 10:
            append(48 + run_length)
        else:
            extend(b"%d" % run_length)
        start = end + 1
        end = find(b"\x01", start)
    return bytes(out)


def encode_plain(data):
    """Per-letter loop; best when short runs are everywhere."""
    out = []
    append = out.append
    extend = out.extend
    previous = data[0]
    count = 1
    for letter in data[1:]:
        if letter == previous:
            count += 1
        else:
            append(previous)
            if count < 10:
                append(48 + count)
            else:
                extend(b"%d" % count)
            previous = letter
            count = 1
    append(previous)
    if count < 10:
        append(48 + count)
    else:
        extend(b"%d" % count)
    return bytes(out)


def sample_rates(data):
    """Estimate (runs per letter, long runs per letter) from samples.

    Three windows (start, middle, end) guard against an input whose
    character changes along its length.
    """
    size = len(data)
    window = 1024
    starts = (0, (size - window) // 2, size - window)
    runs = 0
    long_runs = 0
    sampled = 0
    for start in starts:
        chunk = data[start:start + window]
        sampled += len(chunk)
        previous = -1
        run_length = 0
        for letter in chunk:
            if letter == previous:
                run_length += 1
            else:
                runs += 1
                if run_length >= 2:
                    long_runs += 1
                previous = letter
                run_length = 1
        if run_length >= 2:
            long_runs += 1
    return runs / sampled, long_runs / sampled


def encode(data):
    if len(data) < 20000:
        return encode_plain(data)
    run_rate, long_rate = sample_rates(data)
    # Rough per-letter costs measured on 900k-letter inputs, in the
    # same arbitrary units; only their ordering matters.
    plain_cost = 30 + 40 * run_rate
    sparse_cost = 4 + 650 * long_rate
    few_runs_cost = 3 + 260 * run_rate
    if sparse_cost <= plain_cost and sparse_cost <= few_runs_cost:
        return encode_sparse_doubles(data)
    if few_runs_cost <= plain_cost:
        return encode_few_runs(data)
    return encode_plain(data)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read().rstrip(b"\r\n")
    result = encode(data) if data else b""
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "wb") as handle:
        handle.write(result)


if __name__ == "__main__":
    main()
