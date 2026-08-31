from decimal import Decimal


def calculate_change(
    balance: Decimal,
    denominations
):

    remaining = int(balance)

    result = []

    # Highest denomination first
    denominations = sorted(
        denominations,
        key=lambda x: int(x.value),
        reverse=True
    )

    for denomination in denominations:

        value = int(denomination.value)

        available = denomination.available_count

        if value <= 0:
            continue

        required_count = remaining // value

        use_count = min(
            required_count,
            available
        )

        if use_count > 0:

            result.append({
                "value": value,
                "count": use_count
            })

            remaining -= (
                value * use_count
            )

    if remaining != 0:

        return None

    return result