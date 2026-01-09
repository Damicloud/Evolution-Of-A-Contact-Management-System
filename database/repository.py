"""Contact Repository - Database operations with clean separation of concerns"""
import sqlite3
import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple
from contextlib import contextmanager

from models.contact import Contact
from config import config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContactRepository:
    """
    Repository class for managing contact persistence in SQLite.
    Provides CRUD operations with proper error handling and migrations.
    """
    
    def __init__(self, db_file: str = None):
        self.db_file = db_file or config.db_file
        self.connection: Optional[sqlite3.Connection] = None
        self._deleted_contacts: List[Contact] = []  # For undo functionality
        
    def connect(self) -> None:
        """Establish database connection and ensure schema is current"""
        try:
            self.connection = sqlite3.connect(self.db_file)
            self.connection.row_factory = sqlite3.Row
            self._migrate_schema()
            logger.info(f"Connected to database: {self.db_file}")
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            raise
            
    def close(self) -> None:
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("Database connection closed")
            
    @contextmanager
    def get_cursor(self):
        """Context manager for database cursor operations"""
        if not self.connection:
            self.connect()
        cursor = self.connection.cursor()
        try:
            yield cursor
            self.connection.commit()
        except sqlite3.Error as e:
            self.connection.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            cursor.close()
            
    def _migrate_schema(self) -> None:
        """Create or update database schema"""
        with self.get_cursor() as cursor:
            # Check if table exists
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='contacts'"
            )
            table_exists = cursor.fetchone()
            
            if not table_exists:
                # Create new table with full schema
                cursor.execute('''
                    CREATE TABLE contacts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                        email TEXT,
                        phone TEXT,
                        notes TEXT,
                        address TEXT,
                        birthday TEXT,
                        contact_group TEXT,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                logger.info("Created contacts table with new schema")
            else:
                # Check and add missing columns (migration)
                cursor.execute("PRAGMA table_info(contacts)")
                columns = {info[1] for info in cursor.fetchall()}
                
                migrations = [
                    ("address", "TEXT"),
                    ("birthday", "TEXT"),
                    ("contact_group", "TEXT"),
                    ("created_at", "TEXT DEFAULT CURRENT_TIMESTAMP"),
                ]
                
                for col_name, col_type in migrations:
                    if col_name not in columns:
                        cursor.execute(f"ALTER TABLE contacts ADD COLUMN {col_name} {col_type}")
                        logger.info(f"Added column: {col_name}")
                        
            # Also check for old 'names' table and migrate data
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='names'"
            )
            old_table_exists = cursor.fetchone()
            
            if old_table_exists:
                logger.info("Found old 'names' table, migrating data...")
                try:
                    cursor.execute('''
                        INSERT OR IGNORE INTO contacts (name, email, phone, notes)
                        SELECT name, email, phone, notes FROM names
                    ''')
                    cursor.execute("DROP TABLE names")
                    logger.info("Migration from 'names' table complete")
                except sqlite3.Error as e:
                    logger.warning(f"Could not migrate old data: {e}")

    # CRUD Operations
    
    def create(self, contact: Contact) -> Contact:
        """Insert a new contact into the database"""
        with self.get_cursor() as cursor:
            cursor.execute('''
                INSERT INTO contacts (name, email, phone, notes, address, birthday, contact_group, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                contact.name,
                contact.email,
                contact.phone,
                contact.notes,
                contact.address,
                contact.birthday.isoformat() if contact.birthday else None,
                contact.group,
                contact.created_at.isoformat() if contact.created_at else datetime.now().isoformat()
            ))
            contact.id = cursor.lastrowid
            logger.info(f"Created contact: {contact.name} (ID: {contact.id})")
            return contact
            
    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        """Retrieve a contact by ID"""
        with self.get_cursor() as cursor:
            cursor.execute('''
                SELECT id, name, email, phone, notes, address, birthday, contact_group, created_at
                FROM contacts WHERE id = ?
            ''', (contact_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_contact(row)
            return None
            
    def get_by_name(self, name: str) -> Optional[Contact]:
        """Retrieve a contact by name (case-insensitive)"""
        with self.get_cursor() as cursor:
            cursor.execute('''
                SELECT id, name, email, phone, notes, address, birthday, contact_group, created_at
                FROM contacts WHERE name = ? COLLATE NOCASE
            ''', (name,))
            row = cursor.fetchone()
            if row:
                return self._row_to_contact(row)
            return None
            
    def get_all(self, order_by: str = "name", ascending: bool = True) -> List[Contact]:
        """Retrieve all contacts with optional sorting"""
        valid_columns = {"name", "email", "created_at", "contact_group"}
        if order_by not in valid_columns:
            order_by = "name"
            
        direction = "ASC" if ascending else "DESC"
        collate = "COLLATE NOCASE" if order_by in ("name", "email") else ""
        
        with self.get_cursor() as cursor:
            cursor.execute(f'''
                SELECT id, name, email, phone, notes, address, birthday, contact_group, created_at
                FROM contacts ORDER BY {order_by} {collate} {direction}
            ''')
            return [self._row_to_contact(row) for row in cursor.fetchall()]
            
    def update(self, contact: Contact) -> bool:
        """Update an existing contact"""
        if not contact.id:
            logger.error("Cannot update contact without ID")
            return False
            
        with self.get_cursor() as cursor:
            cursor.execute('''
                UPDATE contacts 
                SET name = ?, email = ?, phone = ?, notes = ?, 
                    address = ?, birthday = ?, contact_group = ?
                WHERE id = ?
            ''', (
                contact.name,
                contact.email,
                contact.phone,
                contact.notes,
                contact.address,
                contact.birthday.isoformat() if contact.birthday else None,
                contact.group,
                contact.id
            ))
            success = cursor.rowcount > 0
            if success:
                logger.info(f"Updated contact: {contact.name} (ID: {contact.id})")
            return success
            
    def delete(self, contact_id: int) -> bool:
        """Delete a contact by ID, storing for potential undo"""
        # Store for undo before deleting
        contact = self.get_by_id(contact_id)
        if contact:
            self._deleted_contacts.append(contact)
            # Keep only last 10 deleted contacts
            if len(self._deleted_contacts) > 10:
                self._deleted_contacts.pop(0)
                
        with self.get_cursor() as cursor:
            cursor.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
            success = cursor.rowcount > 0
            if success:
                logger.info(f"Deleted contact ID: {contact_id}")
            return success
            
    def undo_last_delete(self) -> Optional[Contact]:
        """Restore the last deleted contact"""
        if not self._deleted_contacts:
            return None
            
        contact = self._deleted_contacts.pop()
        contact.id = None  # Reset ID for new insert
        return self.create(contact)
        
    # Search and Filter
    
    def search(self, query: str) -> List[Contact]:
        """Search contacts by name, email, phone, or notes"""
        search_param = f"%{query}%"
        with self.get_cursor() as cursor:
            cursor.execute('''
                SELECT id, name, email, phone, notes, address, birthday, contact_group, created_at
                FROM contacts 
                WHERE name LIKE ? COLLATE NOCASE 
                   OR email LIKE ? COLLATE NOCASE 
                   OR phone LIKE ? COLLATE NOCASE
                   OR notes LIKE ? COLLATE NOCASE
                   OR address LIKE ? COLLATE NOCASE
                ORDER BY name COLLATE NOCASE ASC
            ''', (search_param,) * 5)
            return [self._row_to_contact(row) for row in cursor.fetchall()]
            
    def filter_by_group(self, group: str) -> List[Contact]:
        """Filter contacts by group"""
        with self.get_cursor() as cursor:
            cursor.execute('''
                SELECT id, name, email, phone, notes, address, birthday, contact_group, created_at
                FROM contacts WHERE contact_group = ? COLLATE NOCASE
                ORDER BY name COLLATE NOCASE ASC
            ''', (group,))
            return [self._row_to_contact(row) for row in cursor.fetchall()]
            
    def get_groups(self) -> List[str]:
        """Get list of all unique groups in use"""
        with self.get_cursor() as cursor:
            cursor.execute('''
                SELECT DISTINCT contact_group FROM contacts 
                WHERE contact_group IS NOT NULL AND contact_group != ''
                ORDER BY contact_group
            ''')
            return [row[0] for row in cursor.fetchall()]
            
    # Statistics
    
    def get_statistics(self) -> dict:
        """Get contact statistics"""
        contacts = self.get_all()
        if not contacts:
            return {"total": 0}
            
        name_lengths = [len(c.name) for c in contacts]
        
        return {
            "total": len(contacts),
            "with_email": sum(1 for c in contacts if c.email),
            "with_phone": sum(1 for c in contacts if c.phone),
            "with_notes": sum(1 for c in contacts if c.notes),
            "with_address": sum(1 for c in contacts if c.address),
            "with_birthday": sum(1 for c in contacts if c.birthday),
            "min_name_length": min(name_lengths),
            "max_name_length": max(name_lengths),
            "avg_name_length": sum(name_lengths) / len(contacts),
            "groups": self.get_groups()
        }
        
    # Backup and Restore
    
    def backup(self, backup_path: str = None) -> str:
        """Create a backup of the database"""
        if not backup_path:
            backup_dir = Path(config.db_backup_dir)
            backup_dir.mkdir(exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = str(backup_dir / f"contacts_backup_{timestamp}.db")
            
        shutil.copy2(self.db_file, backup_path)
        logger.info(f"Created backup: {backup_path}")
        return backup_path
        
    def restore(self, backup_path: str) -> bool:
        """Restore database from backup"""
        if not Path(backup_path).exists():
            logger.error(f"Backup file not found: {backup_path}")
            return False
            
        self.close()
        shutil.copy2(backup_path, self.db_file)
        self.connect()
        logger.info(f"Restored from backup: {backup_path}")
        return True
        
    def name_exists(self, name: str, exclude_id: int = None) -> bool:
        """Check if a contact name already exists (case-insensitive)"""
        with self.get_cursor() as cursor:
            if exclude_id:
                cursor.execute(
                    "SELECT id FROM contacts WHERE name = ? COLLATE NOCASE AND id != ?",
                    (name, exclude_id)
                )
            else:
                cursor.execute(
                    "SELECT id FROM contacts WHERE name = ? COLLATE NOCASE",
                    (name,)
                )
            return cursor.fetchone() is not None
            
    def _row_to_contact(self, row) -> Contact:
        """Convert database row to Contact object"""
        from datetime import date
        
        birthday = None
        if row["birthday"]:
            try:
                birthday = date.fromisoformat(row["birthday"])
            except (ValueError, TypeError):
                pass
                
        created_at = datetime.now()
        if row["created_at"]:
            try:
                created_at = datetime.fromisoformat(row["created_at"])
            except (ValueError, TypeError):
                pass
        
        return Contact(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            phone=row["phone"],
            notes=row["notes"],
            address=row["address"],
            birthday=birthday,
            group=row["contact_group"],
            created_at=created_at
        )
        
    def __enter__(self):
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
