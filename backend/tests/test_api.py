"""API endpoint tests"""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health_check():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "docs" in data


def test_hardware_info():
    """Test hardware info endpoint"""
    response = client.get("/api/v1/hardware/info")
    assert response.status_code == 200
    data = response.json()
    assert "cpu_count" in data
    assert "total_memory" in data
    assert "gpus" in data


def test_list_engines():
    """Test engines list endpoint"""
    response = client.get("/api/v1/engines")
    assert response.status_code == 200
    engines = response.json()
    assert isinstance(engines, list)
    assert len(engines) > 0  # At least mock engine


def test_create_job():
    """Test job creation"""
    job_data = {
        "engine": "mock",
        "output_format": "glb",
        "prompt": "Test model"
    }
    response = client.post("/api/v1/jobs", json=job_data)
    assert response.status_code == 201
    job = response.json()
    assert job["status"] == "pending"
    assert job["parameters"]["engine"] == "mock"


def test_list_jobs():
    """Test jobs list endpoint"""
    response = client.get("/api/v1/jobs")
    assert response.status_code == 200
    jobs = response.json()
    assert isinstance(jobs, list)
