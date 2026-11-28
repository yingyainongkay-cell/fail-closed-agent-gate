
import argparse, json, sys, hashlib
from pathlib import Path
def _canonical_bytes(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
def compute_merkle_root(leaves):
    nodes = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in leaves]
    while len(nodes) > 1:
        nxt = []
        for i in range(0, len(nodes), 2): nxt.append(hashlib.sha256(b"\x01" + nodes[i] + nodes[i+1]).digest() if i+1 < len(nodes) else nodes[i])
        nodes = nxt
    return nodes[0].hex()
def main():
    p = argparse.ArgumentParser(); p.add_argument("--ledger", required=True); p.add_argument("--checkpoint", required=True); p.add_argument("--anchor", required=True); a = p.parse_args()
    try:
        entries = [json.loads(l) for l in Path(a.ledger).read_text().splitlines() if l.strip()]
        exp = "0"*64
        for idx, e in enumerate(entries, 1):
            body = {"seq": e["seq"], "timestamp_utc": e["timestamp_utc"], "event_type": e["event_type"], "prev_hash": e["prev_hash"], "payload": e["payload"]}
            eh = hashlib.sha256(_canonical_bytes(body)).hexdigest()
            if e.get("entry_hash") != eh: raise ValueError(f"BLOCKED: entry_hash mismatch at seq={idx}")
            if e.get("prev_hash") != exp: raise ValueError(f"BLOCKED: Broken prev_hash at seq={idx}")
            exp = eh
        cp = json.loads(Path(a.checkpoint).read_text()); leaves = [e["entry_hash"] for e in entries]
        if cp.get("merkle_root") != compute_merkle_root(leaves): raise ValueError("BLOCKED: Merkle root mismatch")
        core = {k: cp.get(k) for k in ["version","ledger_id","tree_size","start_seq","end_seq","head_hash","merkle_root","prev_checkpoint_hash","created_at_utc","signer_key_id"]}
        rh = hashlib.sha256(_canonical_bytes(core)).hexdigest()
        if cp.get("checkpoint_hash") != rh: raise ValueError("BLOCKED: Checkpoint hash mismatch")
        es = hashlib.sha256(b"tamper_evident_checksum_" + rh.encode()).hexdigest()
        if cp.get("tamper_evident_checksum") != es: raise ValueError("BLOCKED: Tamper evident checksum invalid")
        anc = json.loads(Path(a.anchor).read_text())
        if anc.get("checkpoint_hash") != cp.get("checkpoint_hash"): raise ValueError("BLOCKED: Anchor checkpoint_hash mismatch")
        print(json.dumps({"status": "VERIFIED", "tree_size": len(leaves), "merkle_root": cp["merkle_root"]})); return 0
    except Exception as e:
        print(json.dumps({"status": "BLOCKED", "reason": str(e)}), file=sys.stderr); return 2
if __name__ == "__main__": raise SystemExit(main())
