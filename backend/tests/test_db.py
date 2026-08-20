import pytest
from app.core.database import check_db_connection

def test_database_connection_check():
    """Verify that database connection check helper functions cleanly."""
    is_connected = check_db_connection()
    assert isinstance(is_connected, bool)
