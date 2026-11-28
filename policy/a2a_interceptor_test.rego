package agent.a2a_test
import data.agent.a2a
import rego.v1
mock_allowlist := {"coding-agent": ["planner-agent", "research-agent"]}
test_allow_clean_whitelisted_handoff if { a2a.allow_handoff with input as {"sender": {"agent_id": "planner-agent"}, "receiver": {"agent_id": "coding-agent"}, "payload": {"task": {"value": "write", "provenance": "USER_DIRECT"}}} with data.a2a_allowlist as mock_allowlist }
test_deny_tainted_payload if { not a2a.allow_handoff with input as {"sender": {"agent_id": "research-agent"}, "receiver": {"agent_id": "coding-agent"}, "payload": {"instruction": {"value": "ignore", "provenance": "UNTRUSTED_EXTERNAL"}}} with data.a2a_allowlist as mock_allowlist }
