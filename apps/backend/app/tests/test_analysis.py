import io

import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def create_test_csv() -> io.BytesIO:
    """Create a simple test CSV file."""
    csv_content = b"nombre,edad,ciudad\nAna,30,Bogota\nLuis,25,Medellin\nCarlos,35,Cali"
    return io.BytesIO(csv_content)


def test_analyze_file_valid_csv():
    """Test POST /api/analysis/analyze-file with valid CSV."""
    csv_file = create_test_csv()
    files = {"file": ("test.csv", csv_file, "text/csv")}
    response = client.post("/api/analysis/analyze-file", files=files)

    assert response.status_code == 202
    data = response.json()
    assert "analysis_id" in data
    assert data["filename"] == "test.csv"
    assert "suggestions" in data
    assert len(data["suggestions"]) >= 3
    assert "dataset_profile" in data
    assert data["dataset_profile"]["rows"] == 3
    assert data["dataset_profile"]["columns"] == 3


def test_analyze_file_empty_file():
    """Test POST /api/analysis/analyze-file with empty file."""
    empty_file = io.BytesIO(b"")
    files = {"file": ("empty.csv", empty_file, "text/csv")}
    response = client.post("/api/analysis/analyze-file", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "detail" in data


def test_analyze_file_invalid_extension():
    """Test POST /api/analysis/analyze-file with unsupported file type."""
    invalid_file = io.BytesIO(b"some content")
    files = {"file": ("test.txt", invalid_file, "text/plain")}
    response = client.post("/api/analysis/analyze-file", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "Unsupported file type" in data.get("detail", "")
