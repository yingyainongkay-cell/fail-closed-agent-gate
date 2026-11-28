import json, subprocess, sys
from pathlib import Path
from src.token_ledger import AppendOnlyTokenLedger, create_checkpoint, write_anchor_file
V = Path(__file__).resolve().parent.parent / 'scripts/standalone_ledger_verifier.py'
def test_tamper(tmp_path):
    lp, cp_p, ap = tmp_path/'l.jsonl', tmp_path/'cp.json', tmp_path/'a.json'; led = AppendOnlyTokenLedger(lp); led.append_event(event_type='EVENT', payload={'sbom':'pkg-A'}); entries=[json.loads(l) for l in lp.read_text().splitlines()]; cp=create_checkpoint(entries); write_anchor_file(cp, ap); entries[0]['payload']['sbom']='pkg-EVIL'; lp.write_text('\n'.join(json.dumps(e) for e in entries)+'\n'); cp_p.write_text(json.dumps(cp)); r=subprocess.run([sys.executable, str(V), '--ledger', str(lp), '--checkpoint', str(cp_p), '--anchor', str(ap)], capture_output=True, text=True); assert r.returncode==2
