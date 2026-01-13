def strtobool(val: str) -> int:
    """Return 1 for truthy strings, 0 for falsey strings, else raise ValueError.

    This mirrors the legacy behavior of distutils.util.strtobool for compatibility in tests.
    """
    if not isinstance(val, str):
        raise ValueError("val must be a string")
    v = val.strip().lower()
    if v in ("y", "yes", "t", "true", "on", "1"):
        return 1
    if v in ("n", "no", "f", "false", "off", "0"):
        return 0
    raise ValueError(f"invalid truth value {val!r}")
