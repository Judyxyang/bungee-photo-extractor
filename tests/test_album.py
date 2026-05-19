"""
tests/test_album.py — Unit tests for album generation.
"""
import os
import pytest
import tempfile
from src.config import AlbumConfig
from src.album.album_generator import generate_album


class TestAlbumGenerator:
    def test_album_created_no_photos(self):
        """Album should still generate even with no photos."""
        cfg = AlbumConfig(
            customer_name="Test User",
            base_name="Test Bungy",
            jump_date="2024-01-01",
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = generate_album([], tmp, cfg)
            assert os.path.exists(path)
            assert path.endswith(".pdf")

    def test_album_filename_uses_customer_name(self):
        cfg = AlbumConfig(customer_name="Jane Doe", jump_date="2024-01-01")
        with tempfile.TemporaryDirectory() as tmp:
            path = generate_album([], tmp, cfg)
            assert "Jane_Doe" in os.path.basename(path)
