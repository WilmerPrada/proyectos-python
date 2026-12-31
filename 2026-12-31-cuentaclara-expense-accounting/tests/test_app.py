import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app, euros, parse_amount  # noqa: E402


@pytest.fixture()
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    app.config.update(TESTING=True)
    return app.test_client()


def test_parse_amount_spanish_and_dot():
    assert parse_amount("24,90") == 2490
    assert parse_amount("24.90") == 2490
    assert parse_amount("100") == 10000
    with pytest.raises(ValueError):
        parse_amount("0")
    with pytest.raises(ValueError):
        parse_amount("abc")


def test_euros_format():
    assert euros(158775) == "1.587,75 €"
    assert euros(-500) == "-5,00 €"


def test_dashboard_and_api_totals(client):
    month = date.today().strftime("%Y-%m")
    page = client.get(f"/?mes={month}")
    assert page.status_code == 200
    assert "Tu dinero, claro." in page.get_data(as_text=True)
    data = client.get(f"/api/resumen?mes={month}").get_json()
    assert data["income_cents"] == 287000
    assert data["expense_cents"] == 128225
    assert data["balance_cents"] == 158775


def test_create_search_and_delete_expense(client):
    today = date.today().isoformat()
    response = client.post("/nuevo", data={
        "concept": "Libro de contabilidad", "kind": "expense", "category_id": "10",
        "amount": "19,95", "occurred_on": today, "payment_method": "Tarjeta", "notes": "",
    })
    assert response.status_code == 302
    found = client.get("/movimientos", query_string={"q": "contabilidad"})
    assert "Libro de contabilidad" in found.get_data(as_text=True)
    assert "19,95 €" in found.get_data(as_text=True)


def test_invalid_amount_is_rejected(client):
    response = client.post("/nuevo", data={
        "concept": "Gasto malo", "kind": "expense", "category_id": "5",
        "amount": "-4", "occurred_on": date.today().isoformat(),
        "payment_method": "Tarjeta", "notes": "",
    })
    assert response.status_code == 200
    assert "importe válido" in response.get_data(as_text=True)


def test_budget_upsert_and_csv_export(client):
    month = date.today().strftime("%Y-%m")
    response = client.post("/presupuestos", data={
        "month": month, "category_id": "5", "amount": "350,00"})
    assert response.status_code == 302
    page = client.get(f"/presupuestos?mes={month}").get_data(as_text=True)
    assert "350,00 €" in page
    csv_response = client.get(f"/exportar.csv?mes={month}")
    assert csv_response.status_code == 200
    assert "Alquiler" in csv_response.get_data(as_text=True)


def test_404(client):
    assert client.get("/no-existe").status_code == 404
