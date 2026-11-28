package agent.gate
import rego.v1
default allow := false
allow if { count(deny) == 0; valid_session_context; action_permitted_for_role }
valid_session_context if { is_string(input.session.user_id); is_string(input.session.role); is_array(input.context_witnesses); count(input.context_witnesses) > 0 }
action_permitted_for_role if { input.proposal.action in data.rbac[input.session.role] }
deny contains "ERR_MISSING_CONTEXT_WITNESS" if { not valid_session_context }
deny contains "ERR_ACTION_NOT_PERMITTED_FOR_ROLE" if { not action_permitted_for_role }
