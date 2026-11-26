# =============================================================================
# CSF302 Lab 7 - Q2: Huffman Coding
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. build a Huffman tree from the character frequencies of a text file
   (priority queue with heapq)
2. print the code table
3. encode the file to a bit string, decode it, verify it matches
4. compression ratio vs 8-bit fixed-length codes for >= 3 files
Usage: python Lab7_Q2_Huffman.py [file1 file2 ...]
       (defaults: english_353.txt, dna_353.txt, Lab7_Q1_ActivityKnapsack.py)
"""

import heapq
import math
import os
import sys

HERE_353 = os.path.dirname(os.path.abspath(__file__))


class Node353:
    def __init__(self, freq_353, ch_353=None, left_353=None, right_353=None):
        self.freq_353 = freq_353
        self.ch_353 = ch_353
        self.left_353 = left_353
        self.right_353 = right_353

    def is_leaf_353(self):
        return self.ch_353 is not None


# ---------------------------------------------------------------------------
# 1. build the tree
# ---------------------------------------------------------------------------
def frequencies_353(text_353):
    freq_353 = {}
    for ch_353 in text_353:
        freq_353[ch_353] = freq_353.get(ch_353, 0) + 1
    return freq_353


def build_huffman_353(freq_353):
    # heap entries: (frequency, tie-break counter, node); the counter keeps
    # the order deterministic and avoids comparing Node objects
    heap_353 = []
    counter_353 = 0
    for ch_353, f_353 in sorted(freq_353.items()):
        heap_353.append((f_353, counter_353, Node353(f_353, ch_353)))
        counter_353 += 1
    heapq.heapify(heap_353)
    if len(heap_353) == 1:                       # one distinct symbol
        f_353, _, only_353 = heap_353[0]
        return Node353(f_353, left_353=only_353)
    while len(heap_353) > 1:                     # n-1 merges
        f1_353, _, a_353 = heapq.heappop(heap_353)
        f2_353, _, b_353 = heapq.heappop(heap_353)
        heapq.heappush(heap_353, (f1_353 + f2_353, counter_353,
                                  Node353(f1_353 + f2_353, left_353=a_353, right_353=b_353)))
        counter_353 += 1
    return heap_353[0][2]


def make_codes_353(root_353):
    codes_353 = {}

    def walk_353(node_353, prefix_353):
        if node_353 is None:
            return
        if node_353.is_leaf_353():
            codes_353[node_353.ch_353] = prefix_353 or "0"
            return
        walk_353(node_353.left_353, prefix_353 + "0")
        walk_353(node_353.right_353, prefix_353 + "1")

    walk_353(root_353, "")
    return codes_353


# ---------------------------------------------------------------------------
# 3. encode / decode
# ---------------------------------------------------------------------------
def encode_353(text_353, codes_353):
    return "".join(codes_353[ch_353] for ch_353 in text_353)


def decode_353(bits_353, root_353):
    out_353 = []
    node_353 = root_353
    for b_353 in bits_353:
        node_353 = node_353.left_353 if b_353 == "0" else node_353.right_353
        if node_353.is_leaf_353():
            out_353.append(node_353.ch_353)
            node_353 = root_353
    return "".join(out_353)


def show_char_353(ch_353):
    return {"\n": "\\n", " ": "' '", "\t": "\\t", "\r": "\\r"}.get(ch_353, ch_353)


def is_prefix_free_353(codes_353):
    cs_353 = sorted(codes_353.values())
    return all(not cs_353[i_353 + 1].startswith(cs_353[i_353]) for i_353 in range(len(cs_353) - 1))


def process_file_353(path_353, max_rows_353=None):
    with open(path_353, encoding="utf-8") as f_353:
        text_353 = f_353.read()
    freq_353 = frequencies_353(text_353)
    root_353 = build_huffman_353(freq_353)
    codes_353 = make_codes_353(root_353)
    name_353 = os.path.basename(path_353)

    print(f"===== {name_353}: {len(text_353)} characters, {len(freq_353)} distinct =====")
    print(f"  {'char':>6} {'freq':>6} {'bits':>4}  code")
    rows_353 = sorted(freq_353.items(), key=lambda kv_353: (-kv_353[1], kv_353[0]))
    shown_353 = rows_353 if max_rows_353 is None else rows_353[:max_rows_353]
    for ch_353, f_353 in shown_353:
        print(f"  {show_char_353(ch_353):>6} {f_353:>6} {len(codes_353[ch_353]):>4}  "
              f"{codes_353[ch_353]}")
    if len(shown_353) < len(rows_353):
        print(f"  ... {len(rows_353) - len(shown_353)} rarer symbols not shown")

    bits_353 = encode_353(text_353, codes_353)
    decoded_353 = decode_353(bits_353, root_353)
    fixed_bits_353 = 8 * len(text_353)
    n_353 = len(text_353)
    entropy_353 = -sum(f_353 / n_353 * math.log2(f_353 / n_353) for f_353 in freq_353.values())
    print(f"  prefix-free code: {is_prefix_free_353(codes_353)}")
    print(f"  first 64 encoded bits: {bits_353[:64]}")
    print(f"  decoded text == original: {decoded_353 == text_353}")
    print(f"  8-bit fixed : {fixed_bits_353} bits")
    print(f"  Huffman     : {len(bits_353)} bits "
          f"(+ code table, not counted)")
    print(f"  average     : {len(bits_353) / n_353:.3f} bits/char "
          f"(entropy {entropy_353:.3f}, fixed-length minimum "
          f"{math.ceil(math.log2(max(2, len(freq_353))))})")
    print(f"  ratio Huffman/fixed = {len(bits_353) / fixed_bits_353:.3f}  "
          f"-> saves {100 * (1 - len(bits_353) / fixed_bits_353):.1f} %\n")
    return name_353, n_353, len(freq_353), fixed_bits_353, len(bits_353), entropy_353, \
        decoded_353 == text_353


def main_353():
    if len(sys.argv) > 1:
        files_353 = sys.argv[1:]
    else:
        files_353 = [os.path.join(HERE_353, f_353) for f_353 in
                     ["english_353.txt", "dna_353.txt", "Lab7_Q1_ActivityKnapsack.py"]]
    results_353 = []
    for i_353, p_353 in enumerate(files_353):
        results_353.append(process_file_353(p_353, max_rows_353=None if i_353 < 2 else 25))
    print("Summary")
    print(f"{'file':<30} {'chars':>7} {'symbols':>8} {'8-bit bits':>11} {'Huffman bits':>13} "
          f"{'bits/char':>10} {'entropy':>8} {'ratio':>6} {'ok':>4}")
    for nm_353, n_353, k_353, fb_353, hb_353, h_353, ok_353 in results_353:
        print(f"{nm_353:<30} {n_353:>7} {k_353:>8} {fb_353:>11} {hb_353:>13} "
              f"{hb_353 / n_353:>10.3f} {h_353:>8.3f} {hb_353 / fb_353:>6.3f} {str(ok_353):>4}")


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Results (full code tables in Lab7_Q2_output.txt):
#   file                          chars  symbols  8-bit bits  Huffman bits  bits/char  entropy  ratio
#   english_353.txt                2079       45       16632          9067      4.361    4.321  0.545
#   dna_353.txt                    6100        5       48800         11716      1.921    1.802  0.240
#   Lab7_Q1_ActivityKnapsack.py   12962       80      103696         61902      4.776    4.751  0.597
# For all three files the bit string decodes back to exactly the original text.
#
# * The code is prefix-free (no code is the start of another), so the bit
#   string can be decoded left to right without separators by walking the
#   tree from the root.
# * Frequent symbols get short codes: in the English text the space (356)
#   and 'e' (193) get 3 bits, while letters seen once get 11 bits.
# * The average code length is always within 1 bit of the Shannon entropy
#   (4.361 vs 4.321, 1.921 vs 1.802, 4.776 vs 4.751), which is the bound
#   Huffman coding guarantees (H <= L < H + 1) for a code that assigns a
#   whole number of bits to each symbol.
# * Compression vs 8-bit fixed length depends on how skewed the distribution
#   is and how many distinct symbols there are: the DNA file (A and T are 40%
#   each, C and G 10% each, plus newline) needs only ~1.9 bits/char -> 24% of
#   the original size; English prose -> 54.5%; Python source has more distinct
#   symbols (80) and flatter frequencies -> 59.7%.
#   These ratios ignore the cost of storing the code table, which matters for
#   small files.
# * Building the tree does n-1 merges with O(log n) heap operations each:
#   O(n log n) for n distinct symbols, plus O(L) to count, encode and decode
#   a text of length L.
# =============================================================================
