"""Policy tests over the Terraform source: plan section 1 guardrails and NFR-07.

Implements: T-008, T-009, TC-32, TC-39
Derived from the plan (sections 1, 12, 13) and requirements NFR-07, not from reading how the modules are written.
They parse `.tf` text, so they run offline in seconds and need no cloud, Docker or terraform binary.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

TF_ROOT = Path(__file__).resolve().parents[4] / "deploy" / "customer-churn-prediction" / "terraform"
TF_FILES = sorted(p for p in TF_ROOT.rglob("*.tf") if ".terraform" not in p.parts)
ALL_TEXT = {p: re.sub(r"(?m)^\s*(#|//).*$", "", p.read_text(encoding="utf-8")) for p in TF_FILES}


def _blocks(text: str, kind: str) -> list[tuple[str, str]]:
    """Return (type, body) for each `resource "<kind>" "<name>" { ... }` using brace matching."""
    found: list[tuple[str, str]] = []
    for m in re.finditer(rf'resource\s+"({kind})"\s+"[^"]+"\s*\{{', text):
        depth, i = 1, m.end()
        while depth and i < len(text):
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        found.append((m.group(1), text[m.end() : i - 1]))
    return found


def _resources(kind: str, *, include_bootstrap: bool = False) -> list[tuple[Path, str]]:
    """Resources of a type. `bootstrap/` (Terraform state account, no customer data, deviation D-1) is opt-in."""
    return [
        (p, body)
        for p, t in ALL_TEXT.items()
        if include_bootstrap or "bootstrap" not in p.parts
        for _, body in _blocks(t, kind)
    ]


def test_terraform_sources_are_present() -> None:
    assert TF_FILES, f"no .tf files under {TF_ROOT}"


@pytest.mark.covers("TC-32")
@pytest.mark.parametrize("kind", ["azurerm_storage_account", "azurerm_key_vault"])
def test_data_services_have_no_public_network_by_default(kind: str) -> None:
    for path, body in _resources(kind):
        m = re.search(r"public_network_access_enabled\s*=\s*(\S+)", body)
        assert m, f"{path.name}: {kind} must set public_network_access_enabled"
        assert m.group(1) in {"false", "var.public_network_access_for_bootstrap"}, f"{path.name}: {m.group(0)}"


@pytest.mark.covers("TC-32")
def test_bootstrap_switch_for_key_vault_defaults_to_false() -> None:
    text = ALL_TEXT[TF_ROOT / "modules" / "key-vault" / "main.tf"]
    block = re.search(r'variable\s+"public_network_access_for_bootstrap"\s*\{(.*?)\n\}', text, re.S)
    assert block
    assert re.search(r"default\s*=\s*false", block.group(1))
    for p, t in ALL_TEXT.items():
        if "envs" in p.parts:
            assert not re.search(r"key_vault_public_network_access_for_bootstrap\s*=\s*true", t)


@pytest.mark.covers("TC-32")
def test_storage_requires_tls12_no_shared_keys_and_cmk() -> None:
    accounts = _resources("azurerm_storage_account")
    assert accounts
    for path, body in accounts:
        assert re.search(r'min_tls_version\s*=\s*"TLS1_2"', body), path.name
        assert re.search(r"shared_access_key_enabled\s*=\s*false", body), path.name
        assert re.search(r"allow_nested_items_to_be_public\s*=\s*false", body), path.name
    lakes = [b for p, b in accounts if "data-lake" in p.parts]
    assert lakes
    for body in lakes:
        assert "customer_managed_key" in body


@pytest.mark.covers("TC-32")
def test_key_vault_has_purge_protection_and_rbac() -> None:
    vaults = _resources("azurerm_key_vault")
    assert vaults
    for path, body in vaults:
        assert re.search(r"purge_protection_enabled\s*=\s*true", body), path.name
        assert re.search(r"rbac_authorization_enabled\s*=\s*true", body), path.name


@pytest.mark.covers("TC-32")
def test_every_private_data_service_has_a_private_endpoint() -> None:
    text = "\n".join(ALL_TEXT.values())
    for sub in ("vault", "blob", "dfs"):
        assert re.search(rf'subresource_names\s*=\s*\["{sub}"\]|toset\(\[[^\]]*"{sub}"', text), sub


@pytest.mark.covers("TC-32")
def test_every_subnet_has_an_nsg_denying_internet_inbound() -> None:
    text = ALL_TEXT[TF_ROOT / "modules" / "network" / "main.tf"]
    assert "azurerm_subnet_network_security_group_association" in text
    assert re.search(r'access\s*=\s*"Deny"', text)
    assert re.search(r'source_address_prefix\s*=\s*"Internet"', text)


@pytest.mark.covers("TC-39")
def test_no_gpu_vm_sizes() -> None:
    gpu = re.compile(r'"Standard_(NC|ND|NV)\w*"')
    for path, text in ALL_TEXT.items():
        assert not gpu.search(text), f"{path}: GPU SKUs are out of scope (CPU only)"


@pytest.mark.covers("TC-39")
def test_pipeline_identities_use_federation_not_secrets() -> None:
    text = "\n".join(ALL_TEXT.values())
    assert "azuread_application_federated_identity_credential" in text
    for forbidden in ("azuread_application_password", "azuread_service_principal_password", "client_secret"):
        assert forbidden not in text, forbidden


@pytest.mark.covers("TC-39")
def test_no_role_grants_write_on_crm_billing_or_campaign_systems() -> None:
    for path, text in ALL_TEXT.items():
        for word in ("crm", "billing", "campaign"):
            for m in re.finditer(rf"(?i)role_definition_name[^\n]*{word}", text):
                pytest.fail(f"{path.name}: role assignment mentions {word}: {m.group(0)}")


@pytest.mark.covers("TC-39")
def test_only_read_only_and_scoped_roles_for_pipelines() -> None:
    text = ALL_TEXT[TF_ROOT / "modules" / "identity" / "main.tf"]
    roles = set(re.findall(r'role\s*=\s*"([^"]+)"', text))
    assert roles == {"Reader", "Contributor"}
    assert "Owner" not in text
    assert "User Access Administrator" not in text


def test_pipeline_apply_identity_is_bound_to_the_environment_subject() -> None:
    text = ALL_TEXT[TF_ROOT / "modules" / "identity" / "main.tf"]
    assert re.search(r'subject\s*=\s*"repo:\$\{var\.github_repository\}:environment:', text)
    assert re.search(r'subject\s*=\s*"repo:\$\{var\.github_repository\}:pull_request"', text)


def test_api_roles_match_the_plan_role_matrix() -> None:
    text = ALL_TEXT[TF_ROOT / "modules" / "identity" / "main.tf"]
    for role in ("Churn.Score.Read", "Churn.Threshold.Admin", "Churn.Model.Promote", "Churn.Privileged"):
        assert f'"{role}"' in text


@pytest.mark.parametrize(
    "env_dir", sorted(p.parent for p in TF_FILES if p.parent.parent.name == "envs" and p.name == "main.tf")
)
def test_environments_tag_resources_and_parameterise_region(env_dir: Path) -> None:
    text = ALL_TEXT[env_dir / "main.tf"]
    for tag in ("app", "environment", "owner", "data_class", "cost_center"):
        assert re.search(rf"\b{tag}\s*=", text), tag
    assert "var.location" in text
    assert not re.search(r'location\s*=\s*"[a-z]+india"', text), "region must not be hard-coded in env main.tf"


def test_no_literal_subscription_or_tenant_ids_committed() -> None:
    guid = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")
    for path in TF_FILES:
        assert not guid.search(path.read_text(encoding="utf-8")), path.name


@pytest.mark.covers("TC-32")
def test_state_account_is_entra_only_default_deny_tls12() -> None:
    """Deviation D-1: the state account may be public-network but must be locked down."""
    state = [b for p, b in _resources("azurerm_storage_account", include_bootstrap=True) if "bootstrap" in p.parts]
    assert len(state) == 1
    body = state[0]
    for pattern in (
        r"shared_access_key_enabled\s*=\s*false",
        r'min_tls_version\s*=\s*"TLS1_2"',
        r'default_action\s*=\s*"Deny"',
        r"allow_nested_items_to_be_public\s*=\s*false",
    ):
        assert re.search(pattern, body), pattern
