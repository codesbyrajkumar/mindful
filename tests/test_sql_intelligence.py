from backend.intelligence.schemas import (
    AIResponse,
    GatewayResponse,
)
from backend.sql.charts import generate_chart
from backend.sql.intelligence import SQLIntelligence
from backend.sql.schema import inspect_database_schema
from backend.sql.statistics import (
    calculate_financial_metrics,
    calculate_statistics,
)


class FakeGateway:
    def generate(self, request, budget):
        budget.reserve_request(100, 100)
        budget.record_usage(100, 50)

        return GatewayResponse(
            response=AIResponse(
                text=(
                    '{"sql":"SELECT COUNT(*) AS total '
                    'FROM customers",'
                    '"explanation":"Count all customers",'
                    '"answerable":true}'
                ),
                provider="gemini",
                model="test-model",
                input_tokens=100,
                output_tokens=50,
            ),
            attempts=[],
        )


def test_database_schema(client):
    schema = inspect_database_schema()

    assert len(schema) == 6
    assert "customers" in schema
    assert "documents" not in schema


def test_schema_api(client):
    response = client.get("/api/sql/schema")

    assert response.status_code == 200
    assert len(response.json()) == 6


def test_statistics():
    result = calculate_statistics(
        ["amount"],
        [[10], [20], [30]],
    )

    assert result["amount"]["sum"] == 60
    assert result["amount"]["mean"] == 20
    assert result["amount"]["median"] == 20


def test_statistics_null_values():
    result = calculate_statistics(
        ["amount"],
        [[10], [None], [30]],
    )

    assert result["amount"]["count"] == 2


def test_financial_metrics():
    result = calculate_financial_metrics(
        125_000_000,
        87_000_000,
    )

    assert result["profit_paise"] == 38_000_000
    assert result["profit_margin_percent"] == 30.4


def test_zero_revenue():
    result = calculate_financial_metrics(0, 100)

    assert result["profit_margin_percent"] is None


def test_bar_chart():
    chart = generate_chart(
        ["department", "revenue"],
        [["Finance", 100], ["Technology", 200]],
    )

    assert chart["type"] == "bar"
    assert chart["x_key"] == "department"


def test_line_chart():
    chart = generate_chart(
        ["month", "revenue"],
        [["2025-01", 100], ["2025-02", 200]],
    )

    assert chart["type"] == "line"


def test_metric_chart():
    chart = generate_chart(
        ["total"],
        [[100]],
    )

    assert chart["type"] == "metric"


def test_empty_chart():
    assert generate_chart([], []) is None


def test_scatter_chart():
    chart = generate_chart(
        ["revenue", "expenses"],
        [[100, 80], [200, 150]],
    )

    assert chart["type"] == "scatter"


def test_natural_language_sql(client):
    engine = SQLIntelligence(gateway=FakeGateway())

    result = engine.ask("How many customers do we have?")

    assert result.result.rows == [[300]]
    assert result.provider == "gemini"


def test_financial_summary_api(client):
    response = client.get("/api/sql/financial-summary")

    assert response.status_code == 200

    data = response.json()

    assert data["profit_paise"] == (data["revenue_paise"] - data["expenses_paise"])
