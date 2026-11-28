package agent.a2a
import rego.v1
default allow_handoff := false
allow_handoff if { input.sender.agent_id in data.a2a_allowlist[input.receiver.agent_id]; valid_payload_provenance }
valid_payload_provenance if { every param in input.payload { param.provenance != "UNTRUSTED_EXTERNAL" } }
deny contains "ERR_A2A_TAINTED_PAYLOAD" if { not valid_payload_provenance }
