
import hashlib
def _leaf(h): return hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest()
def _node(l, r): return hashlib.sha256(b"\x01" + l + r).digest()
def generate_inclusion_proof(leaves, idx):
    nodes = [_leaf(h) for h in leaves]; proof = []; i = idx
    while len(nodes) > 1:
        nxt = []; ni = 0
        for s in range(0, len(nodes), 2):
            has = s+1 < len(nodes); left = nodes[s]; right = nodes[s+1] if has else None
            if i == s:
                if has: proof.append(("right", right.hex())); nxt.append(_node(left, right))
                else: proof.append(("promote", "")); nxt.append(left)
                ni = len(nxt)-1
            elif has and i == s+1:
                proof.append(("left", left.hex())); nxt.append(_node(left, right)); ni = len(nxt)-1
            else: nxt.append(_node(left, right) if has else left)
        nodes, i = nxt, ni
    return proof
def verify_inclusion_proof(leaf, proof, root):
    try:
        cur = _leaf(leaf)
        for side, sib in proof:
            if side == "promote": continue
            b = bytes.fromhex(sib); cur = _node(cur, b) if side == "right" else _node(b, cur)
        return cur.hex() == root.lower()
    except Exception: return False
