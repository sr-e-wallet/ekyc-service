"""Tests for Face service."""
import pytest
from app.services.face_service import FaceService


class TestFaceService:
    """Test Face service functionality."""
    
    def test_face_service_initialization(self):
        """Test Face service can be initialized."""
        service = FaceService()
        assert service is not None
        assert service.app is not None
    
    def test_calculate_similarity(self):
        """Test similarity calculation."""
        import numpy as np
        service = FaceService()
        
        # Identical embeddings
        emb1 = np.random.rand(512)
        similarity = service._calculate_similarity(emb1, emb1)
        assert similarity > 0.99
        
        # Different embeddings
        emb2 = np.random.rand(512)
        similarity = service._calculate_similarity(emb1, emb2)
        assert 0.0 <= similarity <= 1.0
