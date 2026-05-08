import io

import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def create_test_csv() -> io.BytesIO:
    """Create a simple test CSV file."""
    csv_content = b"nombre,edad,ciudad\nAna,30,Bogota\nLuis,25,Medellin\nCarlos,35,Cali"
    return io.BytesIO(csv_content)


@pytest.fixture
def valid_analysis_id():
    """Fixture to create a valid analysis_id by uploading a file."""
    csv_file = create_test_csv()
    files = {"file": ("test.csv", csv_file, "text/csv")}
    response = client.post("/api/analysis/analyze-file", files=files)
    data = response.json()
    return data["analysis_id"]


def test_chart_data_bar(valid_analysis_id):
    """Test POST /api/charts/chart-data with bar chart."""
    payload = {
        "analysis_id": valid_analysis_id,
        "title": "Test Bar Chart",
        "chart_type": "bar",
        "parameters": {
            "x_axis": "ciudad",
            "y_axis": "count",
            "group_by": "ciudad",
            "limit": 10,
        },
    }
    response = client.post("/api/charts/chart-data", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Bar Chart"
    assert data["chart_type"] == "bar"
    assert "data" in data
    assert isinstance(data["data"], list)
    assert len(data["data"]) > 0


def test_chart_data_pie(valid_analysis_id):
    """Test POST /api/charts/chart-data with pie chart."""
    payload = {
        "analysis_id": valid_analysis_id,
        "title": "Test Pie Chart",
        "chart_type": "pie",
        "parameters": {
            "x_axis": "nombre",
            "y_axis": "count",
            "group_by": "nombre",
            "limit": 10,
        },
    }
    response = client.post("/api/charts/chart-data", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["chart_type"] == "pie"
    assert len(data["data"]) > 0


def test_chart_data_invalid_analysis_id():
    """Test POST /api/charts/chart-data with non-existent analysis_id."""
    payload = {
        "analysis_id": "invalid-id-xyz",
        "title": "Invalid Test",
        "chart_type": "bar",
        "parameters": {
            "x_axis": "col",
            "y_axis": "count",
            "group_by": "col",
            "limit": 10,
        },
    }
    response = client.post("/api/charts/chart-data", json=payload)

    assert response.status_code == 404
    data = response.json()
    assert "not found" in data.get("detail", "").lower()


def test_chart_data_unsupported_type(valid_analysis_id):
    """Test POST /api/charts/chart-data with unsupported chart_type."""
    payload = {
        "analysis_id": valid_analysis_id,
        "title": "Invalid Chart Type",
        "chart_type": "unsupported_type",
        "parameters": {
            "x_axis": "col",
            "y_axis": "count",
        },
    }
    response = client.post("/api/charts/chart-data", json=payload)

    assert response.status_code == 400
    data = response.json()
    assert "Unsupported" in data.get("detail", "")
