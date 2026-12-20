# Implements: M1-05, FR-SOV-03, FR-SOV-04, BR-01, ADR-7
# OPA bundle for the sovereign AI gateway. Mirrors gateway/policy.py: the two must give the same answer for the
# same input (checked by qe/itest/.../test_t03_opa_parity.py). Fail-closed: `allow` is false unless the input is
# well formed and no deny rule fires.
#
# Input: {"request": {"data_region", "classification"},
#         "endpoint": {"cell", "model", "attestation": {"zero_retention", "no_training", "expires"}},
#         "now": RFC 3339 time}
package gateway.routing

allowed_cells := {"na", "eu", "apac"}

known_classifications := {"public", "internal", "customer_data"}

cross_cell_classifications := {"public"}

forbidden_models := {"claude-fable-5-2"}

default allow := false

allow if {
	well_formed
	count(deny) == 0
}

well_formed if {
	is_string(input.request.data_region)
	is_string(input.request.classification)
	is_string(input.endpoint.cell)
	is_string(input.endpoint.model)
	is_string(input.now)
	time.parse_rfc3339_ns(input.now)
}

# A malformed input reports only MALFORMED_INPUT (same as gateway/policy.py); otherwise every violation is listed.
deny := {"MALFORMED_INPUT"} if not well_formed

deny := violation if well_formed

violation contains "REGION_NOT_ALLOWED" if not input.request.data_region in allowed_cells

violation contains "ENDPOINT_REGION_NOT_ALLOWED" if not input.endpoint.cell in allowed_cells

violation contains "CLASSIFICATION_UNKNOWN" if not input.request.classification in known_classifications

violation contains "CROSS_REGION_NOT_ALLOWED" if {
	not input.request.classification in cross_cell_classifications
	input.endpoint.cell != input.request.data_region
}

violation contains "MODEL_FORBIDDEN" if input.endpoint.model in forbidden_models

violation contains "ATTESTATION_MISSING" if not is_object(object.get(input.endpoint, "attestation", null))

violation contains "NO_ZERO_RETENTION" if {
	is_object(object.get(input.endpoint, "attestation", null))
	not input.endpoint.attestation.zero_retention == true
}

violation contains "TRAINING_NOT_EXCLUDED" if {
	is_object(object.get(input.endpoint, "attestation", null))
	not input.endpoint.attestation.no_training == true
}

violation contains "ATTESTATION_EXPIRED" if {
	is_object(object.get(input.endpoint, "attestation", null))
	not attestation_current
}

attestation_current if {
	time.parse_rfc3339_ns(input.endpoint.attestation.expires) > time.parse_rfc3339_ns(input.now)
}
