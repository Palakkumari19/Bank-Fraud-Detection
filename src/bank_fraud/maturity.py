"""Evaluation only. Replay never imports this module."""


def available_at(outcome_end: int, delay_days: int = 7) -> int:
    """UTC second when an episode or negative day becomes evaluable."""
    if type(delay_days) is not int or delay_days < 0:
        raise ValueError("Expected a nonnegative whole-day delay")
    return outcome_end + delay_days * 86400
