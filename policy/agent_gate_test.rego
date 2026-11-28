package agent.gate_test
import data.agent.gate
import rego.v1
mock_rbac := {"admin": ["http_get"]}
test_allow_valid_action if { gate.allow with input as {"session": {"user_id": "u1", "role": "admin"}, "context_witnesses": [{"hash": "x"}], "proposal": {"action": "http_get"}} with data.rbac as mock_rbac }
test_deny_missing_witness if { not gate.allow with input as {"session": {"user_id": "u1", "role": "admin"}, "context_witnesses": [], "proposal": {"action": "http_get"}} with data.rbac as mock_rbac }
