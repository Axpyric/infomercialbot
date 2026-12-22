from __future__ import annotations

import os
from dataclasses import dataclass

from autonomous_builder.execution.permissions import PermissionPolicy


@dataclass
class GitHubAdapterConfig:
    owner: str
    repo: str
    token_env_var: str = "GITHUB_TOKEN"


class GitHubAdapter:
    def __init__(self, config: GitHubAdapterConfig, policy: PermissionPolicy) -> None:
        self.config = config
        self.policy = policy

    def has_credentials(self) -> bool:
        return bool(os.environ.get(self.config.token_env_var, "").strip())

    def describe_target(self) -> dict[str, object]:
        return {
            "owner": self.config.owner,
            "repo": self.config.repo,
            "credentials_present": self.has_credentials(),
            "network_allowed": self.policy.allow_network,
        }

    def push_ref(self, ref: str) -> None:
        self.policy.check("git_push")
        self.policy.check("network")
        raise RuntimeError(f"Refusing live remote push for {ref} in offline mode.")
