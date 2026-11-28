import hashlib
from scripts.merkle_proof import generate_inclusion_proof, verify_inclusion_proof, _leaf, _node
def _root(leaves):
    n = [_leaf(h) for h in leaves]
    while len(n)>1:
        nxt=[]
        for i in range(0,len(n),2): nxt.append(_node(n[i],n[i+1]) if i+1<len(n) else n[i])
        n=nxt
    return n[0].hex()
def test_proof():
    leaves=[hashlib.sha256(f'leaf_{i}'.encode()).hexdigest() for i in range(5)]; root=_root(leaves)
    for i in range(5): assert verify_inclusion_proof(leaves[i], generate_inclusion_proof(leaves,i), root) is True
