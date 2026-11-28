import json
from src.token_ledger import AppendOnlyTokenLedger, create_checkpoint, write_anchor_file
def test_flow(tmp_path):
    lp = tmp_path/'e.jsonl'; led = AppendOnlyTokenLedger(lp); led.append_event(event_type='TOKEN_ISSUED', payload={'jti':'tok_1'}); entries = [json.loads(l) for l in lp.read_text().splitlines()]; cp = create_checkpoint(entries); assert cp['tree_size']==1
