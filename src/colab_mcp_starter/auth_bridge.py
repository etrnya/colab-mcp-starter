"""Infrastructure layer: OS-keyring OAuth session bridge via google-colab-cli.

Never prints, logs, or writes plaintext OAuth tokens (Zero-Leak Invariant).
"""

from __future__ import annotations

from typing import Any


def create_authorized_session() -> Any:
    """Return a refreshing Google AuthorizedSession backed by colab-cli OS keyring.

    Raises:
        RuntimeError: If google-colab-cli is not installed or credentials cannot be loaded.
    """
    try:
        from colab_cli.auth import get_credentials
    except ImportError as exc:
        raise RuntimeError(
            "google-colab-cli is not installed in the active Python environment. "
            "Run scripts/setup_env.ps1 (Windows) or scripts/setup_env.sh (macOS/Linux) first."
        ) from exc

    return get_credentials()
