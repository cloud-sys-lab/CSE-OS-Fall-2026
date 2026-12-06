from collections import OrderedDict, deque
import random


class Policy:
    name = "base"

    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity

    def access(self, page):
        raise NotImplementedError


class FIFO(Policy):
    """Evict the page that has been resident the longest."""
    name = "FIFO"

    def __init__(self, capacity):
        super().__init__(capacity)
        self.queue = deque()
        self.resident = set()

    def access(self, page):
        if page in self.resident:
            return True
        if len(self.queue) == self.capacity:
            self.resident.discard(self.queue.popleft())
        self.queue.append(page)
        self.resident.add(page)
        return False


class RandomPolicy(Policy):
    """Evict a uniformly random resident page (seeded for reproducibility)."""
    name = "Random"

    def __init__(self, capacity, seed=0):
        super().__init__(capacity)
        self.rng = random.Random(seed)
        self.frames = []
        self.resident = set()

    def access(self, page):
        if page in self.resident:
            return True
        if len(self.frames) == self.capacity:
            i = self.rng.randrange(len(self.frames))
            self.resident.discard(self.frames[i])
            self.frames[i] = page
        else:
            self.frames.append(page)
        self.resident.add(page)
        return False


class LRU(Policy):
    """Evict the least recently used page (OrderedDict = hash table + linked list)."""
    name = "LRU"

    def __init__(self, capacity):
        super().__init__(capacity)
        self.pages = OrderedDict()  # first = LRU, last = MRU

    def access(self, page):
        if page in self.pages:
            self.pages.move_to_end(page)
            return True
        if len(self.pages) == self.capacity:
            self.pages.popitem(last=False)
        self.pages[page] = True
        return False


class Clock(Policy):
    """Second-chance / Clock: the usual hardware-friendly approximation of LRU.

    Each frame has a reference bit (set on access). The hand sweeps, clearing
    bits, and evicts the first frame whose bit is already 0.
    """
    name = "Clock"

    def __init__(self, capacity):
        super().__init__(capacity)
        self.frames = [None] * capacity
        self.ref = [False] * capacity
        self.where = {}  # page -> frame index
        self.hand = 0

    def access(self, page):
        if page in self.where:
            self.ref[self.where[page]] = True
            return True
        while self.frames[self.hand] is not None and self.ref[self.hand]:
            self.ref[self.hand] = False
            self.hand = (self.hand + 1) % self.capacity
        victim = self.frames[self.hand]
        if victim is not None:
            del self.where[victim]
        self.frames[self.hand] = page
        self.ref[self.hand] = True
        self.where[page] = self.hand
        self.hand = (self.hand + 1) % self.capacity
        return False


class ARC(Policy):
    """Adaptive Replacement Cache (Megiddo & Modha, 2003).

    T1: pages seen once (recency), T2: pages seen at least twice (frequency).
    B1/B2: ghost lists holding only the page numbers recently evicted from
    T1/T2. A hit in a ghost list adapts the target size `p` of T1.
    Each OrderedDict is ordered LRU (first) -> MRU (last).
    """
    name = "ARC"

    def __init__(self, capacity):
        super().__init__(capacity)
        self.p = 0
        self.t1, self.t2 = OrderedDict(), OrderedDict()
        self.b1, self.b2 = OrderedDict(), OrderedDict()

    def _replace(self, in_b2):
        if self.t1 and (len(self.t1) > self.p or (in_b2 and len(self.t1) == self.p)):
            old, _ = self.t1.popitem(last=False)
            self.b1[old] = True
        else:
            old, _ = self.t2.popitem(last=False)
            self.b2[old] = True

    def access(self, page):
        c = self.capacity
        # Case I: hit in cache
        if page in self.t1:
            del self.t1[page]
            self.t2[page] = True
            return True
        if page in self.t2:
            self.t2.move_to_end(page)
            return True
        # Case II: ghost hit in B1 -> favor recency
        if page in self.b1:
            self.p = min(c, self.p + max(len(self.b2) / len(self.b1), 1))
            self._replace(in_b2=False)
            del self.b1[page]
            self.t2[page] = True
            return False
        # Case III: ghost hit in B2 -> favor frequency
        if page in self.b2:
            self.p = max(0, self.p - max(len(self.b1) / len(self.b2), 1))
            self._replace(in_b2=True)
            del self.b2[page]
            self.t2[page] = True
            return False
        # Case IV: complete miss
        l1 = len(self.t1) + len(self.b1)
        total = l1 + len(self.t2) + len(self.b2)
        if l1 == c:
            if len(self.t1) < c:
                self.b1.popitem(last=False)
                self._replace(in_b2=False)
            else:
                self.t1.popitem(last=False)  # dropped without a ghost entry
        elif l1 < c and total >= c:
            if total == 2 * c:
                self.b2.popitem(last=False)
            self._replace(in_b2=False)
        self.t1[page] = True
        return False


def simulate_min(trace, capacity):
    """Belady's MIN/OPT: evict the resident page used furthest in the future.

    Needs the full trace, so it is an offline upper bound, not a real policy.
    Returns a list of booleans (hit per access), like the online policies.
    """
    n = len(trace)
    next_use = [0] * n          # index of the next access to trace[i]
    last_seen = {}
    for i in range(n - 1, -1, -1):
        next_use[i] = last_seen.get(trace[i], float("inf"))
        last_seen[trace[i]] = i

    resident = {}               # page -> index of its next use
    hits = []
    for i, page in enumerate(trace):
        if page in resident:
            hits.append(True)
        else:
            hits.append(False)
            if len(resident) == capacity:
                victim = max(resident, key=resident.get)
                del resident[victim]
        resident[page] = next_use[i]
    return hits


ONLINE_POLICIES = {
    "FIFO": FIFO,
    "Random": RandomPolicy,
    "LRU": LRU,
    "Clock": Clock,
    "ARC": ARC,
}


def run(policy_name, trace, capacity):
    """Return the per-access hit list for any policy name (including 'MIN')."""
    if policy_name == "MIN":
        return simulate_min(trace, capacity)
    policy = ONLINE_POLICIES[policy_name](capacity)
    return [policy.access(p) for p in trace]


def summarize(hits):
    """Return (hits, faults, hit_rate) for a hit list."""
    h = sum(hits)
    return h, len(hits) - h, (h / len(hits) if hits else 0.0)


def amat(hit_rate, t_mem_ns=100.0, t_disk_ns=10_000_000.0):
    """Average memory access time in ns (lecture formula: P_hit*T_M + P_miss*T_D)."""
    return hit_rate * t_mem_ns + (1.0 - hit_rate) * t_disk_ns
