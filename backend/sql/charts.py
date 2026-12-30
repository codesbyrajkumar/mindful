def generate_chart(
    columns: list[str],
    rows: list[list],
) -> dict | None:
    if not rows or not columns:
        return None

    if len(set(columns)) != len(columns):
        return None

    numeric = []
    categorical = []

    for index, column in enumerate(columns):
        values = [row[index] for row in rows if row[index] is not None]

        if not values:
            continue

        if all(isinstance(value, (int, float)) for value in values):
            numeric.append(column)

        elif all(isinstance(value, str) for value in values):
            categorical.append(column)

    if not numeric:
        return None

    if len(rows) == 1:
        chart_type = "metric"
        x_key = None

    elif categorical:
        x_key = categorical[0]

        temporal = any(
            token in x_key.lower()
            for token in (
                "date",
                "month",
                "year",
                "quarter",
                "period",
            )
        )

        chart_type = "line" if temporal else "bar"

    elif len(numeric) >= 2:
        chart_type = "scatter"
        x_key = numeric[0]
        numeric = numeric[1:]

    else:
        return None

    return {
        "type": chart_type,
        "x_key": x_key,
        "y_keys": numeric[:5],
        "data": [dict(zip(columns, row, strict=True)) for row in rows[:100]],
        "truncated": len(rows) > 100,
    }
