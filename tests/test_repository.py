"""Unit tests for ContactRepository"""
import pytest
import os
import sys
import tempfile
from pathlib import Path
from datetime import date, datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.repository import ContactRepository
from models.contact import Contact


@pytest.fixture
def temp_db():
    """Create a temporary database file for testing"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def repository(temp_db):
    """Create a repository with temp database"""
    repo = ContactRepository(db_file=temp_db)
    repo.connect()
    yield repo
    repo.close()


class TestRepositoryCRUD:
    """Test CRUD operations"""
    
    def test_create_contact(self, repository):
        """Test creating a new contact"""
        contact = Contact(
            name="John Doe",
            email="john@example.com",
            phone="+1234567890"
        )
        
        created = repository.create(contact)
        
        assert created.id is not None
        assert created.name == "John Doe"
        assert created.email == "john@example.com"
        
    def test_get_by_id(self, repository):
        """Test retrieving contact by ID"""
        contact = Contact(name="Jane Doe", email="jane@example.com")
        created = repository.create(contact)
        
        retrieved = repository.get_by_id(created.id)
        
        assert retrieved is not None
        assert retrieved.name == "Jane Doe"
        assert retrieved.email == "jane@example.com"
        
    def test_get_by_name(self, repository):
        """Test retrieving contact by name (case-insensitive)"""
        repository.create(Contact(name="Test User"))
        
        # Exact match
        contact = repository.get_by_name("Test User")
        assert contact is not None
        
        # Case-insensitive
        contact = repository.get_by_name("test user")
        assert contact is not None
        
        contact = repository.get_by_name("TEST USER")
        assert contact is not None
        
    def test_get_all(self, repository):
        """Test retrieving all contacts"""
        repository.create(Contact(name="Alice"))
        repository.create(Contact(name="Bob"))
        repository.create(Contact(name="Charlie"))
        
        all_contacts = repository.get_all()
        
        assert len(all_contacts) == 3
        # Should be sorted by name by default
        assert all_contacts[0].name == "Alice"
        
    def test_update_contact(self, repository):
        """Test updating a contact"""
        contact = repository.create(Contact(name="Original Name"))
        
        contact.name = "Updated Name"
        contact.email = "updated@example.com"
        
        success = repository.update(contact)
        
        assert success
        updated = repository.get_by_id(contact.id)
        assert updated.name == "Updated Name"
        assert updated.email == "updated@example.com"
        
    def test_delete_contact(self, repository):
        """Test deleting a contact"""
        contact = repository.create(Contact(name="To Delete"))
        contact_id = contact.id
        
        success = repository.delete(contact_id)
        
        assert success
        assert repository.get_by_id(contact_id) is None
        
    def test_delete_nonexistent(self, repository):
        """Test deleting non-existent contact"""
        success = repository.delete(99999)
        assert not success


class TestRepositorySearch:
    """Test search functionality"""
    
    def test_search_by_name(self, repository):
        """Test searching by name"""
        repository.create(Contact(name="John Smith"))
        repository.create(Contact(name="Jane Doe"))
        
        results = repository.search("John")
        
        assert len(results) == 1
        assert results[0].name == "John Smith"
        
    def test_search_by_email(self, repository):
        """Test searching by email"""
        repository.create(Contact(name="User 1", email="test@example.com"))
        repository.create(Contact(name="User 2", email="other@example.com"))
        
        results = repository.search("test@")
        
        assert len(results) == 1
        assert results[0].name == "User 1"
        
    def test_search_case_insensitive(self, repository):
        """Test case-insensitive search"""
        repository.create(Contact(name="John Doe"))
        
        assert len(repository.search("john")) == 1
        assert len(repository.search("JOHN")) == 1
        assert len(repository.search("John")) == 1
        
    def test_search_no_results(self, repository):
        """Test search with no matches"""
        repository.create(Contact(name="Alice"))
        
        results = repository.search("xyz123")
        assert len(results) == 0


class TestRepositoryGroups:
    """Test group functionality"""
    
    def test_filter_by_group(self, repository):
        """Test filtering by group"""
        repository.create(Contact(name="Work 1", group="Work"))
        repository.create(Contact(name="Work 2", group="Work"))
        repository.create(Contact(name="Family 1", group="Family"))
        
        work_contacts = repository.filter_by_group("Work")
        
        assert len(work_contacts) == 2
        
    def test_get_groups(self, repository):
        """Test getting unique groups"""
        repository.create(Contact(name="User 1", group="Work"))
        repository.create(Contact(name="User 2", group="Family"))
        repository.create(Contact(name="User 3", group="Work"))
        
        groups = repository.get_groups()
        
        assert set(groups) == {"Work", "Family"}


class TestRepositoryUndo:
    """Test undo functionality"""
    
    def test_undo_delete(self, repository):
        """Test undoing a delete"""
        contact = repository.create(Contact(name="To Delete"))
        original_id = contact.id
        
        repository.delete(original_id)
        assert repository.get_by_id(original_id) is None
        
        restored = repository.undo_last_delete()
        
        assert restored is not None
        assert restored.name == "To Delete"
        # ID will be different after restore
        assert restored.id is not None
        
    def test_undo_nothing(self, repository):
        """Test undo when nothing to undo"""
        result = repository.undo_last_delete()
        assert result is None


class TestRepositoryDuplicates:
    """Test duplicate name handling"""
    
    def test_name_exists(self, repository):
        """Test checking if name exists"""
        repository.create(Contact(name="Existing User"))
        
        assert repository.name_exists("Existing User")
        assert repository.name_exists("existing user")  # Case insensitive
        assert not repository.name_exists("New User")
        
    def test_name_exists_exclude_id(self, repository):
        """Test name exists with ID exclusion"""
        contact = repository.create(Contact(name="User"))
        
        # Same name should not be considered duplicate for same contact
        assert not repository.name_exists("User", exclude_id=contact.id)
        
        # But should be duplicate for other contacts
        assert repository.name_exists("User", exclude_id=99999)


class TestRepositoryStatistics:
    """Test statistics functionality"""
    
    def test_get_statistics(self, repository):
        """Test getting statistics"""
        repository.create(Contact(name="User 1", email="a@b.com"))
        repository.create(Contact(name="User 2", phone="+1234567"))
        repository.create(Contact(name="User 3", email="c@d.com", notes="Some notes"))
        
        stats = repository.get_statistics()
        
        assert stats["total"] == 3
        assert stats["with_email"] == 2
        assert stats["with_phone"] == 1
        assert stats["with_notes"] == 1
        
    def test_statistics_empty(self, repository):
        """Test statistics with no contacts"""
        stats = repository.get_statistics()
        assert stats["total"] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
