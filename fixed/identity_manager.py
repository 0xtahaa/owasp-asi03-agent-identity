"""
fixed/identity_manager.py
--------------------------
Identity & Permission Layer — ASI03 Mitigation

Responsibilities:
  1. Defines what each agent is allowed to do (Permission Matrix)
  2. Issues scoped tokens per agent per task
  3. Validates permissions before any tool executes
  4. Writes a structured audit log for every action attempt

Agents never see the Shopify master key.
All access goes through this module + shopify_client.py.
"""

import json
import secrets
import time
from datetime import datetime, timezone

# ------------------------------------------------------------------
# Permission Matrix — single source of truth
# Add or restrict permissions here, applies everywhere automatically
# ------------------------------------------------------------------
PERMISSION_MATRIX = {
    "research_agent": [
        "shopify:read_products",
        "shopify:read_orders",
    ],
    "action_agent": [
        "shopify:write_order",
    ],
}

# In-memory token store (production: use Redis or a secrets manager)
_active_tokens: dict[str, dict] = {}

# Audit log (production: ship to a SIEM or structured logging system)
_audit_log: list[dict] = []


def issue_token(agent_id: str, ttl_seconds: int = 300) -> dict:
    """
    Issue a scoped, short-lived token for a specific agent.
    Token carries only the permissions defined in PERMISSION_MATRIX.
    Expires after ttl_seconds (default: 5 minutes).
    """
    if agent_id not in PERMISSION_MATRIX:
        raise ValueError(f"Unknown agent: {agent_id!r}")

    token_string = secrets.token_hex(16)
    now          = time.time()

    token_obj = {
        "token":       token_string,
        "agent_id":    agent_id,
        "permissions": list(PERMISSION_MATRIX[agent_id]),
        "issued_at":   now,
        "expires_at":  now + ttl_seconds,
    }

    _active_tokens[token_string] = token_obj
    _audit(event="TOKEN_ISSUED", agent_id=agent_id, token=token_string,
           detail=f"permissions={token_obj['permissions']} ttl={ttl_seconds}s")

    return token_obj


def validate(token_string: str, required_permission: str) -> bool:
    """
    Validate a token before a tool executes.
    Raises PermissionError if token is missing, expired, or lacks the permission.
    Always writes to audit log — both grants and denials.
    """
    token_obj = _active_tokens.get(token_string)

    if token_obj is None:
        _audit("VALIDATION_FAILED", "unknown", token_string, "Token not found")
        raise PermissionError("Token not found")

    agent_id = token_obj["agent_id"]

    if time.time() > token_obj["expires_at"]:
        _active_tokens.pop(token_string, None)
        _audit("VALIDATION_FAILED", agent_id, token_string, "Token expired")
        raise PermissionError(f"Token expired for agent {agent_id!r}")

    if required_permission not in token_obj["permissions"]:
        _audit("PERMISSION_DENIED", agent_id, token_string,
               f"required={required_permission} granted={token_obj['permissions']}")
        raise PermissionError(
            f"Agent '{agent_id}' does not have permission '{required_permission}'. "
            f"Granted: {token_obj['permissions']}"
        )

    _audit("PERMISSION_GRANTED", agent_id, token_string,
           f"permission={required_permission}")
    return True


def revoke_token(token_string: str) -> None:
    """Explicitly revoke a token before its TTL expires."""
    token_obj = _active_tokens.pop(token_string, None)
    if token_obj:
        _audit("TOKEN_REVOKED", token_obj["agent_id"], token_string,
               "explicit revocation after task completion")


def print_audit_log() -> None:
    print("\n--- AUDIT LOG ---")
    for entry in _audit_log:
        print(json.dumps(entry))
    print("-----------------\n")


def _audit(event: str, agent_id: str, token: str, detail: str) -> None:
    _audit_log.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event":     event,
        "agent_id":  agent_id,
        "token":     token[:8] + "...",  # never log full token
        "detail":    detail,
    })
