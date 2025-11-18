"""Tests for API endpoints."""
import pytest
from fastapi import status


class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check returns 200."""
        response = client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "status" in data
        assert "version" in data


class TestRootEndpoint:
    """Test root endpoint."""
    
    def test_root(self, client):
        """Test root endpoint returns service info."""
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "service" in data
        assert "version" in data
        assert "status" in data


class TestDocumentEndpoints:
    """Test document endpoints."""
    
    def test_get_document(self, client, test_document):
        """Test get document by ID."""
        response = client.get(f"/api/v1/documents/{test_document.id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == str(test_document.id)
        assert data["document_type"] == test_document.document_type
    
    def test_get_document_not_found(self, client):
        """Test get non-existent document."""
        import uuid
        fake_id = str(uuid.uuid4())
        response = client.get(f"/api/v1/documents/{fake_id}")
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_get_user_documents(self, client, test_user, test_document):
        """Test get all documents for a user."""
        response = client.get(f"/api/v1/documents/user/{test_user.id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
