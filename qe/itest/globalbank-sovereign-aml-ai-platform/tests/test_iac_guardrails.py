"""Policy tests over the Terraform source: plan section 1 guardrails and NFR-05, NFR-07 (plan test T-51, static part).

Implements: T-51, NFR-05, NFR-07, FR-SOV-05, M0-09
Derived from the plan (sections 1, 9, 12) and requirements, not from how the modules are written. They parse `.tf`
text, so they run offline in seconds and need no cloud, Docker or terraform binary. `terraform validate` and the
Trivy scan run separately in aml-terraform.yml.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

TF_ROOT = Path(__file__).resolve().parents[4] / "deploy" / "globalbank-sovereign-aml-ai-platform" / "terraform"
TF_FILES = sorted(p for p in TF_ROOT.rglob("*.tf") if ".terraform" not in p.parts)
TEXT = {p: re.sub(r"(?m)^\s*(#|//).*$", "", p.read_text(encoding="utf-8")) for p in TF_FILES}
ALL = "\n".join(TEXT.values())


def _blocks(kind: str) -> list[str]:
    """Bodies of `resource "<kind>" "<name>" { ... }` using brace matching."""
    found: list[str] = []
    for text in TEXT.values():
        for m in re.finditer(rf'resource\s+"{kind}"\s+"[^"]+"\s*\{{', text):
            depth, i = 1, m.end()
            while depth and i < len(text):
                depth += {"{": 1, "}": -1}.get(text[i], 0)
                i += 1
            found.append(text[m.end() : i - 1])
    return found


def test_terraform_sources_are_present() -> None:
    assert TF_FILES, f"no .tf files under {TF_ROOT}"


@pytest.mark.covers("T-51", "NFR-05")
def test_no_prc_region_anywhere() -> None:
    # Prose in `description` / `error_message` may say "PRC is not allowed"; only configuration values count.
    code = re.sub(r'(?m)^\s*(description|error_message)\s*=\s*".*"\s*$', "", ALL)
    assert not re.search(r"\bcn-(north|northwest)-1\b|china|\bprc\b", code, re.I)


@pytest.mark.covers("T-51", "NFR-05")
def test_region_variable_is_an_allow_list_without_prc() -> None:
    m = re.search(r'variable\s+"region"\s*\{.*?contains\(\[([^\]]*)\]', ALL, re.S)
    assert m, "region variable must validate against an allow-list"
    regions = set(re.findall(r'"([a-z0-9-]+)"', m.group(1)))
    assert regions <= {"us-east-1", "us-west-2", "ap-southeast-1"}, regions  # constraint C-1, AWS part


@pytest.mark.covers("T-51")
def test_cell_variable_is_limited_to_the_three_jurisdictions() -> None:
    m = re.search(r'variable\s+"cell"\s*\{.*?contains\(\[([^\]]*)\]', ALL, re.S)
    assert m
    assert set(re.findall(r'"([a-z]+)"', m.group(1))) == {"na", "eu", "apac"}


@pytest.mark.covers("T-51")
def test_no_static_cloud_credentials() -> None:
    assert not re.search(r"\b(access_key|secret_key|aws_access_key_id|aws_secret_access_key)\b", ALL, re.I)
    assert "aws_iam_access_key" not in ALL
    assert not re.search(r"AKIA[0-9A-Z]{16}", ALL)


@pytest.mark.covers("T-51", "NFR-05")
def test_kms_keys_rotate() -> None:
    keys = _blocks("aws_kms_key")
    assert keys
    for body in keys:
        assert re.search(r"enable_key_rotation\s*=\s*true", body)


@pytest.mark.covers("T-51", "NFR-05")
def test_eks_api_is_private_and_secrets_are_encrypted() -> None:
    clusters = _blocks("aws_eks_cluster")
    assert clusters
    for body in clusters:
        assert re.search(r"endpoint_public_access\s*=\s*false", body)
        assert re.search(r"resources\s*=\s*\[\s*\"secrets\"\s*\]", body)
        assert "key_arn" in body


@pytest.mark.covers("T-51", "FR-SOV-05")
def test_egress_is_deny_by_default_with_an_empty_allow_list() -> None:
    policies = _blocks("aws_networkfirewall_firewall_policy")
    assert policies
    for body in policies:
        assert re.search(r"stateful_default_actions\s*=\s*\[\s*\"aws:drop_established\"", body)
    var = re.search(r'variable\s+"egress_allowed_domains"\s*\{(.*?)\n\}', ALL, re.S)
    assert var
    assert re.search(r"default\s*=\s*\[\s*\]", var.group(1)), "the allow-list must start empty (fails closed)"


@pytest.mark.covers("T-51", "NFR-05")
def test_private_subnets_never_assign_public_ips() -> None:
    subnets = _blocks("aws_subnet")
    assert subnets
    for body in subnets:
        assert re.search(r"map_public_ip_on_launch\s*=\s*false", body)


@pytest.mark.covers("T-51")
def test_vpc_flow_logs_are_on_and_logs_are_encrypted() -> None:
    assert _blocks("aws_flow_log")
    for body in _blocks("aws_cloudwatch_log_group"):
        assert "kms_key_id" in body


@pytest.mark.covers("T-51", "NFR-07")
def test_cell_spans_three_availability_zones() -> None:
    m = re.search(r'variable\s+"availability_zones"\s*\{.*?length\(var\.availability_zones\)\s*==\s*(\d+)', ALL, re.S)
    assert m
    assert m.group(1) == "3"


@pytest.mark.covers("T-51")
def test_default_security_group_is_locked_down() -> None:
    groups = _blocks("aws_default_security_group")
    assert groups
    for body in groups:
        assert not re.search(r"\b(ingress|egress)\b", body), "default security group must have no rules"


@pytest.mark.covers("T-51")
def test_no_ingress_open_to_the_internet() -> None:
    assert not re.search(r'cidr_ipv4\s*=\s*"0\.0\.0\.0/0"', ALL)
    assert not re.search(r'cidr_blocks\s*=\s*\[\s*"0\.0\.0\.0/0"', ALL)
