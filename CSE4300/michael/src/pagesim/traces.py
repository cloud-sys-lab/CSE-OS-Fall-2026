import gzip


def _open(path, mode):
    if str(path).endswith(".gz"):
        return gzip.open(path, mode + "t")
    return open(path, mode)


def load_accesses(path):
    """Return a list of (op, byte_address) tuples; op is 'R', 'W' or None."""
    out = []
    with _open(path, "r") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            op = parts[0].upper() if len(parts) > 1 else None
            out.append((op, int(parts[-1], 0)))
    return out


def load_trace(path, page_size=4096):
    """Return the page-number sequence for a trace file (what the policies consume)."""
    return [addr // page_size for _, addr in load_accesses(path)]


def save_accesses(path, accesses):
    """Write (op, byte_address) tuples in the format above."""
    with _open(path, "w") as fh:
        for op, addr in accesses:
            fh.write(f"{op} {addr:#x}\n")
