from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass

from karen_payment_executor import PaymentIntent, RailReceipt


@dataclass(frozen=True)
class TrustMainHookupLookup:
    registry_url: str
    hookup_name: str = "palad"
    token_env: str = "TRUST_MAIN_KAREN_TOKEN"
    timeout_s: float = 10.0

    def resolve(self) -> dict:
        override = os.environ.get("TRUST_MAIN_PALAD_ENDPOINT", "").strip()
        if override:
            return {"endpoint_url": override, "active": True, "source": "env_override"}

        req = urllib.request.Request(
            f"{self.registry_url.rstrip('/')}/hooks/{self.hookup_name}",
            method="GET",
            headers={"X-Caller-Bot": "karen"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        if not data.get("active", False) or not str(data.get("endpoint_url", "")).strip():
            raise RuntimeError(f"Hookup '{self.hookup_name}' is inactive or missing endpoint_url")
        return data


class PaladTrustMainAdapter:
    """Routes Karen's signed PaymentIntent through the Palad hookup registered in Trust-Main."""

    def __init__(self, lookup: TrustMainHookupLookup) -> None:
        self.lookup = lookup

    def submit_payment(self, intent: PaymentIntent) -> RailReceipt:
        token = os.environ.get(self.lookup.token_env, "").strip()
        if not token:
            return RailReceipt(False, "failed", "", f"missing_env:{self.lookup.token_env}")

        try:
            hook = self.lookup.resolve()
            endpoint = str(hook["endpoint_url"]).strip()
            body = json.dumps(intent.__dict__, sort_keys=True).encode("utf-8")

            req = urllib.request.Request(
                url=endpoint,
                data=body,
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {token}",
                    "X-Caller-Bot": "karen",
                    "X-Trust-Hookup": self.lookup.hookup_name,
                    "X-Execution-Id": intent.execution_id,
                },
            )
            with urllib.request.urlopen(req, timeout=self.lookup.timeout_s) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            return RailReceipt(
                accepted=bool(data.get("accepted", False)),
                status=data.get("status", "submitted"),
                rail_tx_ref=str(data.get("rail_tx_ref", "")),
                detail=str(data.get("detail", "")),
            )
        except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
            return RailReceipt(False, "failed", "", f"palad_lookup_error:{type(exc).__name__}")
