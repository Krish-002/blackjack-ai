"""Bet sizing utilities including Kelly-inspired scaling."""


def kelly_units(true_count: float, bankroll_units: int = 100) -> int:
    """Convert true count to conservative unit sizing.

    Args:
        true_count: Current true count.
        bankroll_units: Bankroll baseline in betting units.

    Returns:
        Integer number of units to wager.
    """
    _ = bankroll_units
    if true_count <= 1:
        return 1
    if true_count == 2:
        return 2
    if true_count == 3:
        return 4
    return 6
