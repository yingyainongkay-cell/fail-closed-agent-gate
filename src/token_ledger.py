
import hashlib, json, threading
from datetime import datetime, timezone
from pathlib import Path
GENESIS_HASH = "0" * 64
def _canonical_bytes(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
def _sha256_hex(d): return hashlib.sha256(d).hexdigest()
def compute_merkle_root(leaves):
    nodes = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in leaves]
    while len(nodes) > 1:
        nxt = []
        for i in range(0, len(nodes), 2): nxt.append(hashlib.sha256(b"\x01" + nodes[i] + nodes[i+1]).digest() if i+1 < len(nodes) else nodes[i])
        nodes = nxt
    return nodes[0].hex()
class AppendOnlyTokenLedger:
    def __init__(self, pp):
        self.ledger_path = Path(pp); self.ledger_path.parent.mkdir(parents=True, exist_ok=True); self._lock = threading.Lock(); self._last_seq, self._last_hash = self._recover()
    def _recover(self):
        if not self.ledger_path.exists(): return 0, GENESIS_HASH
        s, h = 0, GENESIS_HASH
        for ln, line in enumerate(self.ledger_path.open("r", encoding="utf-8"), 1):
            if not line.strip(): continue
            r = json.loads(line)
            assert r.get("seq") == s+1 and r.get("prev_hash") == h, f"CHAIN BREAK:{ln}"
            s, h = r["seq"], r["entry_hash"]
        return s, h
    def append_event(self, *, event_type, payload):
        nxt = self._last_seq+1; prev = self._last_hash
        ts = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        body = {"seq": nxt, "timestamp_utc": ts, "event_type": event_type, "prev_hash": prev, "payload": payload}
        h = _sha256_hex(_canonical_bytes(body)); rec = {**body, "entry_hash": h}
        self.ledger_path.open("a", encoding="utf-8").write(json.dumps(rec, separators=(",", ":")) + "\n")
        self._last_seq, self._last_hash = nxt, h; return rec
def create_checkpoint(entries, ledger_id="main-ledger", signer_key_id="key-1"):
    leaves = [e["entry_hash"] for e in entries]
    core = {"version": "1.0", "ledger_id": ledger_id, "tree_size": len(entries), "start_seq": 1, "end_seq": len(entries), "head_hash": leaves[-1], "merkle_root": compute_merkle_root(leaves), "prev_checkpoint_hash": None, "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"), "signer_key_id": signer_key_id}
    ch = _sha256_hex(_canonical_bytes(core)); chk = _sha256_hex(b"tamper_evident_checksum_" + ch.encode())
    return {**core, "checkpoint_hash": ch, "tamper_evident_checksum": chk}
def write_anchor_file(cp, ap):
    a = {"ledger_id": cp["ledger_id"], "tree_size": cp["tree_size"], "head_hash": cp["head_hash"], "merkle_root": cp["merkle_root"], "checkpoint_hash": cp["checkpoint_hash"], "signer_key_id": cp["signer_key_id"], "tamper_evident_checksum": cp["tamper_evident_checksum"], "created_at_utc": cp["created_at_utc"]}
    raw = json.dumps(a, sort_keys=True, indent=2).encode("utf-8"); ap = Path(ap); ap.parent.mkdir(parents=True, exist_ok=True); ap.write_bytes(raw); return _sha256_hex(raw)
