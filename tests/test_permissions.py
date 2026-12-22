import pytest

from autonomous_builder.execution.permissions import PermissionDeniedError, PermissionPolicy


def test_default_deny_permissions() -> None:
    policy = PermissionPolicy()
    for op in ("network", "git_push", "destructive"):
        with pytest.raises(PermissionDeniedError):
            policy.check(op)
