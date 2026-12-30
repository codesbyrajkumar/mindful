import math
from statistics import fmean, median, pstdev


def calculate_statistics(
    columns: list[str],
    rows: list[list],
) -> dict:
    result = {}

    for index, column in enumerate(columns):
        values = [
            row[index]
            for row in rows
            if isinstance(row[index], (int, float))
            and not isinstance(row[index], bool)
            and math.isfinite(row[index])
        ]

        if not values:
            continue

        result[column] = {
            "count": len(values),
            "sum": sum(values),
            "mean": fmean(values),
            "median": median(values),
            "minimum": min(values),
            "maximum": max(values),
            "standard_deviation": pstdev(values),
        }

    return result


def calculate_financial_metrics(
    revenue_paise: int,
    expenses_paise: int,
) -> dict:
    profit_paise = revenue_paise - expenses_paise

    return {
        "revenue_paise": revenue_paise,
        "expenses_paise": expenses_paise,
        "profit_paise": profit_paise,
        "profit_margin_percent": (
            round(
                profit_paise / revenue_paise * 100,
                4,
            )
            if revenue_paise
            else None
        ),
        "expense_ratio_percent": (
            round(
                expenses_paise / revenue_paise * 100,
                4,
            )
            if revenue_paise
            else None
        ),
    }
