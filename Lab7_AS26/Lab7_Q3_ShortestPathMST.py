# =============================================================================
# CSF302 Lab 7 - Q3: Shortest Paths and Minimum Spanning Trees
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. Dijkstra with a binary heap; graph read from a file; print distance and
   path from the source to every vertex
2. Kruskal (union-find) and Prim (heap)
3. random connected graphs: Kruskal weight == Prim weight
4. time both at V = 1000, sparse (E ~ 3V) and dense (E ~ V^2/4)
5. one negative edge: an input where Dijkstra is wrong
The binary heap and the edge sort are written by hand (no heapq / sorted)
so that every algorithm is my own implementation; library calls are not used.
Usage: python Lab7_Q3_ShortestPathMST.py [graph_file [source]]
"""

import os
import random
import sys
import time

random.seed(353)
REPEATS_353 = 3
INF_353 = float("inf")
HERE_353 = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# binary min-heap of (key, item) pairs
# ---------------------------------------------------------------------------
class MinHeap353:
    def __init__(self):
        self.a_353 = []

    def __len__(self):
        return len(self.a_353)

    def push_353(self, key_353, item_353):
        a_353 = self.a_353
        a_353.append((key_353, item_353))
        i_353 = len(a_353) - 1
        while i_353 > 0:                                   # sift up
            p_353 = (i_353 - 1) >> 1
            if a_353[p_353][0] <= key_353:
                break
            a_353[i_353] = a_353[p_353]
            i_353 = p_353
        a_353[i_353] = (key_353, item_353)

    def pop_353(self):
        a_353 = self.a_353
        top_353 = a_353[0]
        last_353 = a_353.pop()
        if a_353:
            n_353 = len(a_353)
            i_353 = 0
            key_353 = last_353[0]
            while True:                                    # sift down
                c_353 = 2 * i_353 + 1
                if c_353 >= n_353:
                    break
                if c_353 + 1 < n_353 and a_353[c_353 + 1][0] < a_353[c_353][0]:
                    c_353 += 1
                if a_353[c_353][0] >= key_353:
                    break
                a_353[i_353] = a_353[c_353]
                i_353 = c_353
            a_353[i_353] = last_353
        return top_353


# ---------------------------------------------------------------------------
# 1. Dijkstra (each vertex is finalised the first time it is popped)
# ---------------------------------------------------------------------------
def read_graph_353(path_353):
    rows_353 = []
    with open(path_353, encoding="utf-8") as f_353:
        for line_353 in f_353:
            line_353 = line_353.split("#")[0].strip()
            if line_353:
                rows_353.append(line_353.split())
    V_353, E_353 = int(rows_353[0][0]), int(rows_353[0][1])
    adj_353 = [[] for _ in range(V_353)]
    for u_353, v_353, w_353 in rows_353[1:1 + E_353]:
        adj_353[int(u_353)].append((int(v_353), float(w_353)))
    return V_353, adj_353


def dijkstra_353(adj_353, src_353):
    V_353 = len(adj_353)
    dist_353 = [INF_353] * V_353
    prev_353 = [None] * V_353
    done_353 = [False] * V_353
    dist_353[src_353] = 0
    heap_353 = MinHeap353()
    heap_353.push_353(0, src_353)
    while len(heap_353):
        d_353, u_353 = heap_353.pop_353()
        if done_353[u_353]:
            continue                          # stale entry (lazy deletion)
        done_353[u_353] = True                # dist[u] is final from now on
        for v_353, w_353 in adj_353[u_353]:
            if not done_353[v_353] and d_353 + w_353 < dist_353[v_353]:
                dist_353[v_353] = d_353 + w_353
                prev_353[v_353] = u_353
                heap_353.push_353(dist_353[v_353], v_353)
    return dist_353, prev_353


def path_353(prev_353, v_353):
    p_353 = []
    while v_353 is not None:
        p_353.append(v_353)
        v_353 = prev_353[v_353]
    return p_353[::-1]


def bellman_ford_353(adj_353, src_353):          # checker, handles negatives
    V_353 = len(adj_353)
    dist_353 = [INF_353] * V_353
    dist_353[src_353] = 0
    for _ in range(V_353 - 1):
        changed_353 = False
        for u_353 in range(V_353):
            if dist_353[u_353] == INF_353:
                continue
            for v_353, w_353 in adj_353[u_353]:
                if dist_353[u_353] + w_353 < dist_353[v_353]:
                    dist_353[v_353] = dist_353[u_353] + w_353
                    changed_353 = True
        if not changed_353:
            break
    return dist_353


def fmt_353(x_353):
    if x_353 == INF_353:
        return "inf"
    return str(int(x_353)) if float(x_353).is_integer() else f"{x_353:g}"


def dijkstra_part_353(path_file_353, src_353):
    V_353, adj_353 = read_graph_353(path_file_353)
    dist_353, prev_353 = dijkstra_353(adj_353, src_353)
    print(f"Q3.1 Dijkstra on {os.path.basename(path_file_353)} "
          f"(V = {V_353}, E = {sum(map(len, adj_353))}), source = {src_353}")
    print(f"  {'vertex':>6} {'dist':>6}  path")
    for v_353 in range(V_353):
        p_353 = " -> ".join(map(str, path_353(prev_353, v_353))) \
            if dist_353[v_353] < INF_353 else "unreachable"
        print(f"  {v_353:>6} {fmt_353(dist_353[v_353]):>6}  {p_353}")
    ok_353 = dist_353 == bellman_ford_353(adj_353, src_353)
    for _ in range(200):                      # random non-negative graphs
        n_353 = random.randint(1, 30)
        g_353 = [[(random.randrange(n_353), random.randint(0, 20))
                  for _ in range(random.randint(0, 4))] for _ in range(n_353)]
        s_353 = random.randrange(n_353)
        ok_353 &= dijkstra_353(g_353, s_353)[0] == bellman_ford_353(g_353, s_353)
    print(f"  matches Bellman-Ford on this graph and 200 random graphs: {ok_353}\n")


# ---------------------------------------------------------------------------
# 2. MSTs on an undirected graph given as an edge list [(w, u, v)]
# ---------------------------------------------------------------------------
class UnionFind353:
    def __init__(self, n_353):
        self.parent_353 = list(range(n_353))
        self.rank_353 = [0] * n_353

    def find_353(self, x_353):
        root_353 = x_353
        while self.parent_353[root_353] != root_353:
            root_353 = self.parent_353[root_353]
        while self.parent_353[x_353] != root_353:            # path compression
            self.parent_353[x_353], x_353 = root_353, self.parent_353[x_353]
        return root_353

    def union_353(self, a_353, b_353):
        ra_353, rb_353 = self.find_353(a_353), self.find_353(b_353)
        if ra_353 == rb_353:
            return False
        if self.rank_353[ra_353] < self.rank_353[rb_353]:  # union by rank
            ra_353, rb_353 = rb_353, ra_353
        self.parent_353[rb_353] = ra_353
        if self.rank_353[ra_353] == self.rank_353[rb_353]:
            self.rank_353[ra_353] += 1
        return True


def merge_sort_353(a_353):                       # Lab 1 merge sort idea, by weight
    if len(a_353) <= 1:
        return a_353[:]
    mid_353 = len(a_353) // 2
    L_353 = merge_sort_353(a_353[:mid_353])
    R_353 = merge_sort_353(a_353[mid_353:])
    out_353 = []
    i_353 = j_353 = 0
    while i_353 < len(L_353) and j_353 < len(R_353):
        if L_353[i_353][0] <= R_353[j_353][0]:
            out_353.append(L_353[i_353])
            i_353 += 1
        else:
            out_353.append(R_353[j_353])
            j_353 += 1
    out_353.extend(L_353[i_353:])
    out_353.extend(R_353[j_353:])
    return out_353


def kruskal_353(V_353, edges_353):
    uf_353 = UnionFind353(V_353)
    total_353 = 0
    tree_353 = []
    for w_353, u_353, v_353 in merge_sort_353(edges_353):
        if uf_353.union_353(u_353, v_353):
            total_353 += w_353
            tree_353.append((u_353, v_353, w_353))
            if len(tree_353) == V_353 - 1:
                break
    return total_353, tree_353


def prim_353(V_353, adj_353, root_353=0):
    in_tree_353 = [False] * V_353
    heap_353 = MinHeap353()
    heap_353.push_353(0, (root_353, -1))
    total_353 = 0
    tree_353 = []
    while len(heap_353) and len(tree_353) < V_353 - 1:
        w_353, (u_353, from_353) = heap_353.pop_353()
        if in_tree_353[u_353]:
            continue
        in_tree_353[u_353] = True
        if from_353 >= 0:
            total_353 += w_353
            tree_353.append((from_353, u_353, w_353))
        for v_353, wv_353 in adj_353[u_353]:
            if not in_tree_353[v_353]:
                heap_353.push_353(wv_353, (v_353, u_353))
    return total_353, tree_353


def prim_array_353(V_353, W_353, root_353=0):
    """extra: Prim with a plain array instead of a heap, O(V^2).
    W_353 is a V x V weight matrix with INF for 'no edge'."""
    in_tree_353 = [False] * V_353
    best_353 = [INF_353] * V_353
    best_353[root_353] = 0
    total_353 = 0
    for _ in range(V_353):
        u_353 = -1
        for v_353 in range(V_353):                 # O(V) scan for the minimum
            if not in_tree_353[v_353] and (u_353 < 0 or best_353[v_353] < best_353[u_353]):
                u_353 = v_353
        in_tree_353[u_353] = True
        total_353 += best_353[u_353]
        row_353 = W_353[u_353]
        for v_353 in range(V_353):                 # O(V) key updates
            if not in_tree_353[v_353] and row_353[v_353] < best_353[v_353]:
                best_353[v_353] = row_353[v_353]
    return total_353, None


def random_connected_graph_353(V_353, E_353, wmax_353=1000):
    edges_353 = set()
    order_353 = list(range(V_353))
    random.shuffle(order_353)
    for i_353 in range(1, V_353):                 # random spanning tree first
        a_353, b_353 = order_353[i_353], order_353[random.randrange(i_353)]
        edges_353.add((min(a_353, b_353), max(a_353, b_353)))
    while len(edges_353) < E_353:
        a_353, b_353 = random.randrange(V_353), random.randrange(V_353)
        if a_353 != b_353:
            edges_353.add((min(a_353, b_353), max(a_353, b_353)))
    edge_list_353 = [(random.randint(1, wmax_353), a_353, b_353) for a_353, b_353 in edges_353]
    adj_353 = [[] for _ in range(V_353)]
    for w_353, a_353, b_353 in edge_list_353:
        adj_353[a_353].append((b_353, w_353))
        adj_353[b_353].append((a_353, w_353))
    return edge_list_353, adj_353


def mst_verify_353():
    print("Q3.3 Kruskal vs Prim on random connected graphs")
    print(f"  {'V':>4} {'E':>6} {'Kruskal':>9} {'Prim':>9} {'tree edges':>10}  equal")
    ok_353 = True
    for V_353, E_353 in [(5, 7), (10, 20), (50, 100), (100, 1000), (300, 600),
                         (500, 20000), (1000, 3000)]:
        edges_353, adj_353 = random_connected_graph_353(V_353, E_353)
        k_353, kt_353 = kruskal_353(V_353, edges_353)
        p_353, pt_353 = prim_353(V_353, adj_353)
        eq_353 = k_353 == p_353 and len(kt_353) == len(pt_353) == V_353 - 1
        ok_353 &= eq_353
        print(f"  {V_353:>4} {E_353:>6} {k_353:>9} {p_353:>9} {len(kt_353):>10}  {eq_353}")
    for _ in range(300):
        V_353 = random.randint(2, 40)
        E_353 = random.randint(V_353 - 1, V_353 * (V_353 - 1) // 2)
        edges_353, adj_353 = random_connected_graph_353(V_353, E_353, wmax_353=10)
        ok_353 &= kruskal_353(V_353, edges_353)[0] == prim_353(V_353, adj_353)[0]
    print(f"  equal on the graphs above + 300 small random graphs with many tied "
          f"weights: {ok_353}\n")


def mst_timing_353():
    V_353 = 1000
    print(f"Q3.4 Timing at V = {V_353} (median of {REPEATS_353}, seconds)")
    print(f"  {'graph':>7} {'E':>7} {'Kruskal':>9} {'Prim':>9} {'faster':>8} "
          f"{'Prim O(V^2) array (extra)':>26}  weight K / P / P-array")
    for label_353, E_353 in [("sparse", 3 * V_353), ("dense", V_353 * V_353 // 4)]:
        edges_353, adj_353 = random_connected_graph_353(V_353, E_353)   # outside timing
        W_353 = [[INF_353] * V_353 for _ in range(V_353)]
        for w_353, a_353, b_353 in edges_353:
            W_353[a_353][b_353] = W_353[b_353][a_353] = w_353
        res_353 = {}
        for name_353, fn_353, args_353 in [("Kruskal", kruskal_353, (V_353, edges_353)),
                                           ("Prim", prim_353, (V_353, adj_353)),
                                           ("PrimArr", prim_array_353, (V_353, W_353))]:
            ts_353 = []
            for _ in range(REPEATS_353):
                t0_353 = time.perf_counter()
                w_353, _ = fn_353(*args_353)
                ts_353.append(time.perf_counter() - t0_353)
            ts_353.sort()
            res_353[name_353] = (ts_353[len(ts_353) // 2], w_353)
        tk_353, wk_353 = res_353["Kruskal"]
        tp_353, wp_353 = res_353["Prim"]
        ta_353, wa_353 = res_353["PrimArr"]
        print(f"  {label_353:>7} {len(edges_353):>7} {tk_353:>9.4f} {tp_353:>9.4f} "
              f"{'Kruskal' if tk_353 < tp_353 else 'Prim':>8} {ta_353:>26.4f}  "
              f"{wk_353} / {wp_353} / {wa_353}", flush=True)
    print()


# ---------------------------------------------------------------------------
# 5. negative edge
# ---------------------------------------------------------------------------
def negative_edge_353():
    print("Q3.5 One negative edge breaks Dijkstra")
    # 0->1 (2), 0->2 (5), 2->1 (-4), 1->3 (1)
    adj_353 = [[(1, 2), (2, 5)], [(3, 1)], [(1, -4)], []]
    print("  edges: 0->1 (2), 0->2 (5), 2->1 (-4), 1->3 (1); source 0")
    d_353, prev_353 = dijkstra_353(adj_353, 0)
    bf_353 = bellman_ford_353(adj_353, 0)
    print(f"  {'vertex':>6} {'Dijkstra':>9} {'Bellman-Ford (correct)':>23}  Dijkstra path")
    for v_353 in range(4):
        flag_353 = "" if d_353[v_353] == bf_353[v_353] else "   <-- WRONG"
        print(f"  {v_353:>6} {fmt_353(d_353[v_353]):>9} {fmt_353(bf_353[v_353]):>23}  "
              f"{' -> '.join(map(str, path_353(prev_353, v_353)))}{flag_353}")
    print("  correct shortest path to 1 is 0 -> 2 -> 1 (5 - 4 = 1), to 3 is 0 -> 2 -> 1 -> 3 = 2\n")


def main_353():
    path_file_353 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE_353, "graph_353.txt")
    src_353 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    dijkstra_part_353(path_file_353, src_353)
    mst_verify_353()
    mst_timing_353()
    negative_edge_353()


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Q3.1 Dijkstra on graph_353.txt from vertex 0 gives (dist, path):
#   1: 3 (0-2-1)  2: 2 (0-2)  3: 9 (0-2-4-3)  4: 5 (0-2-4)  5: 20 (0-2-4-5)
#   6: 15 (0-2-4-3-6)  7: 16 (0-2-4-3-6-7)
#   Results agree with Bellman-Ford here and on 200 random graphs with
#   non-negative weights. With a binary heap each edge can push one entry,
#   so the running time is O((V + E) log V).
#
# Q3.3 Kruskal and Prim gave the same MST weight on every graph tested
#   (7 listed graphs up to V = 1000 plus 300 small graphs with weights 1..10,
#   where many ties mean the two trees can differ but the weight cannot).
#
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Q3.4 Timing at V = 1000 (median of 3, seconds):
#   graph       E     Kruskal   Prim (heap)   Prim O(V^2) array (extra)
#   sparse    3000     0.0056      0.0060        0.0560
#   dense   250000     0.5983      0.4064        0.0635
#
#   Sparse (E = 3V): Kruskal wins. Sorting 3000 edges is cheap
#   (E log E ~ 35 000 steps), and union-find with path compression and
#   union by rank is almost O(1) per edge. Prim does a similar number of heap
#   operations but each push/pop in my heap is several Python statements,
#   so its constant factor is larger.
#
#   Dense (E = V^2/4): Prim wins. Kruskal must sort ALL 250 000 edges before
#   it can start (Theta(E log E)), even though only 999 of them end up in the
#   tree. Prim (lazy heap) is also O(E log V) in theory, but it stops as soon
#   as all V vertices are in the tree and it only pushes edges that lead
#   outside the current tree, so in practice it touches far fewer heap
#   entries than Kruskal sorts. The extra array version of Prim (no heap,
#   Theta(V^2) = 10^6 simple steps whatever E is) is the best choice for
#   dense graphs - ~9x faster than Kruskal here - but the slowest on the
#   sparse graph, where V^2 >> E log V.
#   All three always produce the same MST weight.
#
# Q3.5 Negative edge: with edges 0->1 (2), 0->2 (5), 2->1 (-4), 1->3 (1)
#   Dijkstra pops vertex 1 first (dist 2) and marks it final. When vertex 2
#   is popped later, the cheaper route 0->2->1 = 1 is found too late, because
#   1 is already finalised; vertex 3 then also keeps the wrong value 3
#   instead of 2. Dijkstra's greedy choice assumes a path can only get longer
#   when edges are added, which is false with negative weights. Bellman-Ford
#   (which relaxes every edge V-1 times) gets the correct 1 and 2.
# =============================================================================
