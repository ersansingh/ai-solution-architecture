# Implements: T-03, FR-SOV-03, FR-SOV-04, BR-01
# Run with: opa test policy/ -v
package gateway.routing_test

import data.gateway.routing

now := "2026-12-20T09:00:00Z"

good_attestation := {"zero_retention": true, "no_training": true, "expires": "2027-06-30T00:00:00Z"}

make_input(region, classification, cell, model, attestation) := {
	"request": {"data_region": region, "classification": classification},
	"endpoint": {"cell": cell, "model": model, "attestation": attestation},
	"now": now,
}

test_same_cell_attested_customer_data_allowed if {
	routing.allow with input as make_input("eu", "customer_data", "eu", "claude-sonnet-5-5", good_attestation)
}

# FR-SOV-03 acceptance criterion: EU customer data is never sent to NA or APAC endpoints.
test_eu_customer_data_to_na_endpoint_denied if {
	not routing.allow with input as make_input("eu", "customer_data", "na", "claude-sonnet-5-5", good_attestation)
	"CROSS_REGION_NOT_ALLOWED" in routing.deny with input as make_input("eu", "customer_data", "na", "claude-sonnet-5-5", good_attestation)
}

test_eu_customer_data_to_apac_endpoint_denied if {
	not routing.allow with input as make_input("eu", "customer_data", "apac", "claude-sonnet-5-5", good_attestation)
}

test_internal_data_stays_in_cell if {
	not routing.allow with input as make_input("na", "internal", "eu", "claude-sonnet-5-5", good_attestation)
}

test_public_data_may_cross_cells if {
	routing.allow with input as make_input("na", "public", "eu", "claude-sonnet-5-5", good_attestation)
}

test_unknown_classification_denied if {
	not routing.allow with input as make_input("na", "secret", "na", "claude-sonnet-5-5", good_attestation)
}

test_prc_region_denied if {
	not routing.allow with input as make_input("cn", "customer_data", "cn", "any-model", good_attestation)
}

# FR-SOV-04 acceptance criterion: an endpoint without a zero-retention agreement on file is refused.
test_missing_attestation_denied if {
	not routing.allow with input as {"request": {"data_region": "na", "classification": "public"}, "endpoint": {"cell": "na", "model": "m"}, "now": now}
}

test_retention_not_zero_denied if {
	att := {"zero_retention": false, "no_training": true, "expires": "2027-06-30T00:00:00Z"}
	"NO_ZERO_RETENTION" in routing.deny with input as make_input("na", "public", "na", "m", att)
}

test_training_not_excluded_denied if {
	att := {"zero_retention": true, "no_training": false, "expires": "2027-06-30T00:00:00Z"}
	"TRAINING_NOT_EXCLUDED" in routing.deny with input as make_input("na", "public", "na", "m", att)
}

test_expired_attestation_denied if {
	att := {"zero_retention": true, "no_training": true, "expires": "2026-12-01T00:00:00Z"}
	"ATTESTATION_EXPIRED" in routing.deny with input as make_input("na", "public", "na", "m", att)
}

test_attestation_expiring_exactly_now_denied if {
	att := {"zero_retention": true, "no_training": true, "expires": now}
	not routing.allow with input as make_input("na", "public", "na", "m", att)
}

test_forbidden_model_denied_even_when_attested if {
	"MODEL_FORBIDDEN" in routing.deny with input as make_input("na", "public", "na", "claude-fable-5-2", good_attestation)
}

test_malformed_input_denied if {
	not routing.allow with input as {"request": {"data_region": "na"}}
	not routing.allow with input as {}
}
