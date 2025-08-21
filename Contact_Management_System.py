import sys
import sqlite3
import csv

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QPushButton, QListWidget, QLineEdit, QLabel, QMessageBox, QTextEdit,
    QInputDialog, QFileDialog, QFrame
)
from PySide6.QtCore import Qt

# Database file name
DB_FILE = "names.db"

class NameManagerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Contact Management System (SQLite)") # Updated title
        self.setGeometry(100, 100, 800, 600) # Increased window size for new fields

        self.connection = None # Database connection
        self.names = [] # List to hold names currently in memory for display (tuples with ID and Name)

        self.init_db() # Initialize the database (this will handle schema updates/migrations)
        
        self.init_ui() # Initialize UI elements first
        self.load_names() # Then load contacts from DB and update the now-existing UI

    def init_db(self):
        """Initializes the SQLite database and creates/updates the names table.
           Handles migration to enforce case-insensitive unique names."""
        try:
            self.connection = sqlite3.connect(DB_FILE)
            cursor = self.connection.cursor()

            # Check if the 'names' table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='names'")
            table_exists = cursor.fetchone()

            if table_exists:
                # Check current schema for 'name' column's UNIQUE COLLATE NOCASE constraint
                # This is an indirect way to check if the unique constraint is case-insensitive.
                # If we can insert '__TEST_NAME_1__' and then '__test_name_1__' without an IntegrityError,
                # it means the constraint is still case-sensitive (or absent).
                needs_rebuild = False
                try:
                    # Attempt to insert two names that differ only by case to test constraint
                    cursor.execute("INSERT INTO names (name, email, phone, notes) VALUES (?, ?, ?, ?)", ('__TEST_NAME_1__', None, None, None))
                    cursor.execute("INSERT INTO names (name, email, phone, notes) VALUES (?, ?, ?, ?)", ('__test_name_1__', None, None, None))
                    self.connection.rollback() # Rollback the test inserts
                    needs_rebuild = True # If we reached here, the constraint is not NOCASE
                except sqlite3.IntegrityError:
                    self.connection.rollback() # Rollback the failing insert
                    needs_rebuild = False # Constraint is likely already NOCASE
                except Exception as e:
                    # Catch other potential errors during test inserts, e.g., if columns don't exist
                    # This might happen if an older DB version is being checked
                    self.connection.rollback()
                    QMessageBox.warning(self, "DB Schema Check Warning", f"Could not fully verify DB schema (Error: {e}). Proceeding to check for rebuild.")
                    # Assume rebuild might be needed if columns are missing or constraint is off
                    needs_rebuild = True # Treat as needing rebuild if test failed unexpectedly

                if needs_rebuild:
                    reply = QMessageBox.question(self, "Database Schema Update Required",
                        "A previous version of the database schema was detected. To ensure full functionality "
                        "including case-insensitive unique names and new fields, the 'names' table needs to be "
                        "recreated.\n\n"
                        "**WARNING: This will delete ALL existing data in the 'names' table.**\n\n"
                        "Do you want to proceed with this update and data reset?",
                        QMessageBox.Yes | QMessageBox.No)
                    
                    if reply == QMessageBox.Yes:
                        cursor.execute("DROP TABLE IF EXISTS names")
                        self.connection.commit()
                        QMessageBox.information(self, "DB Update", "Database table 'names' successfully dropped and will be recreated.")
                    else:
                        QMessageBox.warning(self, "DB Warning", "Database schema update cancelled. The application may not function correctly with the old schema. "
                                           "Please delete 'names.db' manually or allow recreation for full functionality.")
                        # If user declines, we will still try to create the new table definition,
                        # but CREATE TABLE IF NOT EXISTS will prevent it if the old table still exists.
                        # This might lead to 'no such column' errors later if new columns are missing.
                        pass

            # Create table with desired schema (will only run if table doesn't exist or was dropped)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS names (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE COLLATE NOCASE, -- <<< CRUCIAL CHANGE HERE
                    email TEXT,
                    phone TEXT,
                    notes TEXT
                )
            ''')
            self.connection.commit()

            # --- Add new columns if they don't exist (Migration for non-unique-constrained columns) ---
            # This part is safe to run repeatedly even if the table exists, and handles cases
            # where the user might have declined a full table rebuild but still needs new columns.
            cursor.execute("PRAGMA table_info(names)") # Re-fetch info after potential table recreate
            columns = [info[1] for info in cursor.fetchall()]

            added_columns_msg = []
            if 'email' not in columns:
                cursor.execute("ALTER TABLE names ADD COLUMN email TEXT")
                added_columns_msg.append("'email'")
            if 'phone' not in columns:
                cursor.execute("ALTER TABLE names ADD COLUMN phone TEXT")
                added_columns_msg.append("'phone'")
            if 'notes' not in columns:
                cursor.execute("ALTER TABLE names ADD COLUMN notes TEXT")
                added_columns_msg.append("'notes'")
            
            if added_columns_msg:
                self.connection.commit()
                QMessageBox.information(self, "DB Update", f"Added {', '.join(added_columns_msg)} column(s) to the database.")

            QMessageBox.information(self, "Database Status", f"Database '{DB_FILE}' initialized and updated successfully.")
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"Failed to connect or initialize database: {e}")
            sys.exit(1) # Exit application if DB cannot be initialized

    def load_names(self):
        """Loads all contacts (id, name, email, phone, notes) from the database into the in-memory list."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT id, name, email, phone, notes FROM names ORDER BY name COLLATE NOCASE ASC")
            # Store full record as a tuple: (id, name, email, phone, notes)
            self.names = cursor.fetchall()
        except sqlite3.Error as e:
            QMessageBox.warning(self, "Loading Error", f"Error loading contacts from database: {e}\nStarting with an empty list.")
            self.names = []
        self.update_name_list_display()


    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # --- Left Column (Buttons) ---
        button_layout = QVBoxLayout()
        button_layout.setSpacing(10)

        # Renamed the button and changed its function to use on-screen fields
        self.save_new_button = QPushButton("Save New Contact")
        self.save_new_button.clicked.connect(self.add_names) # This now uses the on-screen fields
        button_layout.addWidget(self.save_new_button)

        # Added a button to clear the input fields
        self.clear_fields_button = QPushButton("Clear Fields")
        self.clear_fields_button.clicked.connect(self.clear_contact_fields)
        button_layout.addWidget(self.clear_fields_button)

        self.search_button = QPushButton("Search Contact")
        self.search_button.clicked.connect(self.search_name)
        button_layout.addWidget(self.search_button)

        self.list_button = QPushButton("List All Contacts")
        self.list_button.clicked.connect(self.list_all_names)
        button_layout.addWidget(self.list_button)

        self.delete_button = QPushButton("Delete Contact")
        self.delete_button.clicked.connect(self.delete_name)
        button_layout.addWidget(self.delete_button)

        self.modify_button = QPushButton("Update Contact Info")
        self.modify_button.clicked.connect(self.modify_name)
        button_layout.addWidget(self.modify_button)

        separator1 = QFrame()
        separator1.setFrameShape(QFrame.HLine)
        separator1.setFrameShadow(QFrame.Sunken)
        button_layout.addWidget(separator1)

        self.filter_button = QPushButton("Filter Contacts")
        self.filter_button.clicked.connect(self.filter_names)
        button_layout.addWidget(self.filter_button)

        self.stats_button = QPushButton("Show Statistics")
        self.stats_button.clicked.connect(self.show_statistics)
        button_layout.addWidget(self.stats_button)

        self.remove_duplicates_button = QPushButton("Remove Duplicates")
        self.remove_duplicates_button.clicked.connect(self.remove_duplicates_action)
        button_layout.addWidget(self.remove_duplicates_button)

        self.export_button = QPushButton("Export Contacts")
        self.export_button.clicked.connect(self.export_names)
        button_layout.addWidget(self.export_button)

        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setFrameShadow(QFrame.Sunken)
        button_layout.addWidget(separator2)

        self.exit_button = QPushButton("Exit")
        self.exit_button.clicked.connect(self.close)
        button_layout.addWidget(self.exit_button)

        button_layout.addStretch(1)

        main_layout.addLayout(button_layout)

        # --- Right Column (Display and Input) ---
        display_layout = QVBoxLayout()
        display_layout.setSpacing(10)

        title_label = QLabel("Manage Your Contacts")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 20px; font-weight: bold")
        display_layout.addWidget(title_label)

        self.name_list_widget = QListWidget()
        self.name_list_widget.itemSelectionChanged.connect(self.update_selected_contact_fields)
        display_layout.addWidget(self.name_list_widget)

        # --- New Section for Contact Details ---
        contact_details_frame = QFrame()
        contact_details_frame.setFrameShape(QFrame.StyledPanel)
        contact_details_frame.setFrameShadow(QFrame.Raised)
        details_layout = QFormLayout(contact_details_frame)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        details_layout.addRow("Name:", self.name_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@example.com")
        details_layout.addRow("Email:", self.email_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+2348012345678")
        details_layout.addRow("Phone:", self.phone_input)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Any additional notes...")
        self.notes_input.setFixedHeight(80)
        details_layout.addRow("Notes:", self.notes_input)

        display_layout.addWidget(contact_details_frame)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: blue;")
        display_layout.addWidget(self.status_label)
        display_layout.addStretch(1)

        main_layout.addLayout(display_layout)


    def update_name_list_display(self, contacts_to_display=None):
        """Updates the QListWidget with contacts, sorted and numbered.
           Contacts here are (id, name, email, phone, notes) tuples."""
        self.name_list_widget.clear()
        
        display_list = contacts_to_display if contacts_to_display is not None else self.names
        
        if display_list:
            sorted_display_list = sorted(display_list, key=lambda x: x[1].lower()) # Sort by name (index 1)
            for i, contact_tuple in enumerate(sorted_display_list):
                self.name_list_widget.addItem(f"{i+1}. {contact_tuple[1]}") # contact_tuple[1] is the name
        self.status_label.setText(f"Displaying {len(display_list)} contacts.")


    def update_selected_contact_fields(self):
        """Updates the input fields when a list item is clicked."""
        selected_items = self.name_list_widget.selectedItems()
        if selected_items:
            selected_display_text = selected_items[0].text()
            selected_name_from_list = selected_display_text.split('. ', 1)[1]

            found_contact = None
            for contact_tuple in self.names:
                if contact_tuple[1] == selected_name_from_list: # Match by exact name displayed
                    found_contact = contact_tuple
                    break

            if found_contact:
                self.name_input.setText(found_contact[1]) # Name
                self.email_input.setText(found_contact[2] if found_contact[2] is not None else "") # Email
                self.phone_input.setText(found_contact[3] if found_contact[3] is not None else "") # Phone
                self.notes_input.setText(found_contact[4] if found_contact[4] is not None else "") # Notes
            else:
                self.clear_contact_fields()
        else:
            self.clear_contact_fields()

    def clear_contact_fields(self):
        """Clears all input fields."""
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.notes_input.clear()

    # --- Action Methods (connected to buttons) ---

    def add_names(self):
        """
        Gathers contact details from the on-screen input fields and attempts to add a new contact.
        """
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        notes = self.notes_input.toPlainText().strip()

        # Handle empty strings for optional fields, converting to None for DB
        email = email if email else None
        phone = phone if phone else None
        notes = notes if notes else None

        if not name:
            QMessageBox.warning(self, "Add Contact Warning", "Contact Name is required. Please enter a name.")
            return

        try:
            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO names (name, email, phone, notes) VALUES (?, ?, ?, ?)",
                           (name, email, phone, notes))
            self.connection.commit()
            QMessageBox.information(self, "Add Contact", f"Contact '{name}' added successfully.")
            self.load_names() # Reload all contacts from DB to refresh display
            self.clear_contact_fields() # Clear fields after adding to prepare for next input
            self.status_label.setText(f"Added new contact: {name}.")

        except sqlite3.IntegrityError: # Catches UNIQUE COLLATE NOCASE constraint violation for 'name'
            QMessageBox.warning(self, "Duplicate Name", f"A contact named '{name}' already exists (case-insensitive). Please choose a unique name or update the existing contact.")
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"Error adding contact: {e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}")

    def search_name(self):
        if not self.names:
            QMessageBox.information(self, "Search Contacts", "No contacts to search. Please add contacts first.")
            return

        search_text, ok = QInputDialog.getText(self, "Search Contacts", "Enter text to search for (name, email, or phone):")
        if not ok or not search_text:
            return
        
        search_text = search_text.strip()
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT id, name, email, phone, notes FROM names 
                WHERE name LIKE ? COLLATE NOCASE OR email LIKE ? COLLATE NOCASE OR phone LIKE ? COLLATE NOCASE
                ORDER BY name COLLATE NOCASE ASC
            """
            search_param = f"%{search_text}%"
            cursor.execute(query, (search_param, search_param, search_param))
            found_contacts = cursor.fetchall()

            if found_contacts:
                results_text = "Found Contacts:\n"
                for contact in found_contacts:
                    results_text += f"Name: {contact[1]}, Email: {contact[2] if contact[2] else 'N/A'}, Phone: {contact[3] if contact[3] else 'N/A'}\n"
                
                QMessageBox.information(self, "Search Result", results_text)
                self.status_label.setText(f"Found {len(found_contacts)} contacts matching '{search_text}'.")
                self.update_name_list_display(found_contacts) # Show search results in list
            else:
                QMessageBox.information(self, "Search Result", f"No contacts found matching '{search_text}'.")
                self.status_label.setText(f"No contacts found for '{search_text}'.")
                self.update_name_list_display(self.names) # Revert to all names

        except sqlite3.Error as e:
            QMessageBox.warning(self, "Database Error", f"Error searching contacts: {e}")


    def list_all_names(self):
        self.load_names() # Reloads from DB, automatically updates display
        if not self.names:
            QMessageBox.information(self, "List Contacts", "No contacts in the list yet.")
        self.status_label.setText(f"Displaying all {len(self.names)} contacts.")

    def delete_name(self):
        # We need the ID to delete reliably
        selected_item = self.name_list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Delete Contact", "Please select a contact from the list to delete.")
            return
        
        selected_name_from_list = selected_item.text().split('. ', 1)[1] # Get name as displayed in list
        
        # Find the ID of the selected contact by name (since list only shows name)
        contact_id_to_delete = None
        for contact_tuple in self.names:
            if contact_tuple[1] == selected_name_from_list:
                contact_id_to_delete = contact_tuple[0] # contact_tuple[0] is the ID
                break
        
        if contact_id_to_delete is None:
            QMessageBox.warning(self, "Delete Contact", "Could not find selected contact in database. Please refresh list.")
            self.load_names() # Attempt to resync
            return

        reply = QMessageBox.question(self, "Confirm Deletion",
                                     f"Are you sure you want to delete contact: '{selected_name_from_list}'?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                cursor = self.connection.cursor()
                cursor.execute("DELETE FROM names WHERE id = ?", (contact_id_to_delete,))
                self.connection.commit()
                QMessageBox.information(self, "Delete Contact", f"Contact '{selected_name_from_list}' deleted successfully.")
                self.load_names()
                self.clear_contact_fields()
                self.status_label.setText(f"Deleted contact: '{selected_name_from_list}'.")
            except sqlite3.Error as e:
                QMessageBox.critical(self, "Database Error", f"Error deleting contact: {e}")
        else:
            self.status_label.setText("Deletion cancelled.")

    def modify_name(self):
        # To modify, we need the ID of the selected contact
        selected_item = self.name_list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Update Contact", "Please select a contact from the list to update.")
            return
        
        selected_name_from_list = selected_item.text().split('. ', 1)[1]
        
        # Find the full contact tuple including its ID from the in-memory list
        contact_to_update = None
        for contact_tuple in self.names:
            if contact_tuple[1] == selected_name_from_list:
                contact_to_update = contact_tuple
                break

        if contact_to_update is None:
            QMessageBox.warning(self, "Update Contact", "Could not find selected contact in database. Please refresh list.")
            self.load_names() # Attempt to resync
            return

        contact_id = contact_to_update[0]
        old_name = contact_to_update[1] # The name as it is in the database
        
        # Get current values from input fields
        new_name = self.name_input.text().strip()
        new_email = self.email_input.text().strip()
        new_phone = self.phone_input.text().strip()
        new_notes = self.notes_input.toPlainText().strip()

        # Handle empty strings for optional fields
        new_email = new_email if new_email else None
        new_phone = new_phone if new_phone else None
        new_notes = new_notes if new_notes else None

        if not new_name:
            QMessageBox.warning(self, "Input Warning", "Name cannot be empty. Update cancelled.")
            return

        try:
            cursor = self.connection.cursor()
            # Check for duplicate name if the name is being changed (case-insensitive check)
            if new_name.lower() != old_name.lower():
                cursor.execute("SELECT id FROM names WHERE name LIKE ? COLLATE NOCASE", (new_name,))
                existing_contact = cursor.fetchone()
                # If another contact with this name exists AND it's not the current contact being updated
                if existing_contact and existing_contact[0] != contact_id:
                    QMessageBox.warning(self, "Duplicate Name", f"A contact named '{new_name}' already exists (case-insensitive). Please choose a unique name.")
                    return

            cursor.execute("UPDATE names SET name = ?, email = ?, phone = ?, notes = ? WHERE id = ?",
                           (new_name, new_email, new_phone, new_notes, contact_id))
            self.connection.commit()
            QMessageBox.information(self, "Update Contact", f"Contact '{old_name}' updated successfully to '{new_name}'.")
            self.load_names() # Reload to reflect changes
            self.clear_contact_fields() # Clear fields after update
            self.status_label.setText(f"Updated contact: {old_name} -> {new_name}.")

        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"Error updating contact: {e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}")

    def filter_names(self):
        if not self.names:
            QMessageBox.information(self, "Filter Contacts", "No contacts to filter. Please add contacts first.")
            self.update_name_list_display()
            return

        filter_text, ok = QInputDialog.getText(self, "Filter Contacts", "Enter text to filter contacts (name, email, phone, or notes):")
        if not ok:
            self.load_names()
            self.status_label.setText("Filter cancelled. Displaying all contacts.")
            return
        
        filter_text = filter_text.strip()
        if not filter_text:
            QMessageBox.information(self, "Filter Contacts", "No filter text entered. Displaying all contacts.")
            self.load_names()
            self.status_label.setText("Filter cleared. Displaying all contacts.")
            return

        try:
            cursor = self.connection.cursor()
            query = """
                SELECT id, name, email, phone, notes FROM names 
                WHERE name LIKE ? COLLATE NOCASE OR email LIKE ? COLLATE NOCASE OR phone LIKE ? COLLATE NOCASE OR notes LIKE ? COLLATE NOCASE
                ORDER BY name COLLATE NOCASE ASC
            """
            search_param = f"%{filter_text}%"
            cursor.execute(query, (search_param, search_param, search_param, search_param))
            filtered_contacts = cursor.fetchall()

            if filtered_contacts:
                QMessageBox.information(self, "Filter Result", f"Displaying {len(filtered_contacts)} filtered contacts.")
                self.update_name_list_display(filtered_contacts)
                self.status_label.setText(f"Filtered for '{filter_text}'. ({len(filtered_contacts)} results)")
            else:
                QMessageBox.information(self, "Filter Result", f"No contacts found matching '{filter_text}'. Displaying all contacts.")
                self.load_names()
                self.status_label.setText(f"No results for '{filter_text}'.")
        except sqlite3.Error as e:
            QMessageBox.warning(self, "Database Error", f"Error filtering contacts: {e}")
            
    def show_statistics(self):
        if not self.names:
            QMessageBox.information(self, "Contact Statistics", "No contacts to calculate statistics for. Please add contacts first.")
            return
        
        total_contacts = len(self.names)
        
        if total_contacts == 0:
            stats_msg = "No contacts in the list."
        else:
            name_lengths = [len(contact[1]) for contact in self.names] # contact[1] is the name
            min_length = min(name_lengths)
            max_length = max(name_lengths)
            avg_length = sum(name_lengths) / total_contacts

            contacts_with_email = sum(1 for contact in self.names if contact[2])
            contacts_with_phone = sum(1 for contact in self.names if contact[3])
            contacts_with_notes = sum(1 for contact in self.names if contact[4])

            stats_msg = (f"--- Contact Statistics ---\n"
                         f"Total Contacts: {total_contacts}\n"
                         f"Shortest Name Length: {min_length}\n"
                         f"Longest Name Length: {max_length}\n"
                         f"Average Name Length: {avg_length:.2f}\n"
                         f"Contacts with Email: {contacts_with_email}\n"
                         f"Contacts with Phone: {contacts_with_phone}\n"
                         f"Contacts with Notes: {contacts_with_notes}\n")

        QMessageBox.information(self, "Contact Statistics", stats_msg)
        self.status_label.setText("Displayed contact statistics.")

    def remove_duplicates_action(self):
        if not self.names:
            QMessageBox.information(self, "Remove Duplicates", "No contacts to remove duplicates from. Please add contacts first.")
            return
        
        # Since 'name' is UNIQUE COLLATE NOCASE, duplicates on 'name' are already prevented.
        # This button now serves to inform the user about this.
        QMessageBox.information(self, "Remove Duplicates", "The database is configured to prevent duplicate contact names (case-insensitive). "
                                                           "Any attempts to add duplicate names are already blocked by the system.\n\n"
                                                           "If you wish to manage duplicates based on other field combinations, "
                                                           "the database schema would need to be adjusted.")
        self.status_label.setText("Duplicate name handling managed by database's unique constraint.")


    def export_names(self):
        if not self.names:
            QMessageBox.information(self, "Export Contacts", "No contacts to export.")
            return

        filename, _ = QFileDialog.getSaveFileName(self, 'Save contacts to', "contacts.csv", "CSV Files (*.csv);;Text Files (*.txt);;All Files (*.*)")
        
        if filename:
            try:
                cursor = self.connection.cursor()
                # Select all columns except ID for export
                cursor.execute("SELECT name, email, phone, notes FROM names ORDER BY name COLLATE NOCASE ASC")
                contacts_data = cursor.fetchall()

                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    # Write header
                    writer.writerow(['Name', 'Email', 'Phone', 'Notes'])
                    # Write data
                    writer.writerows(contacts_data)

                QMessageBox.information(self, "Export Successful", f"Contacts exported successfully to:\n{filename}")
                self.status_label.setText("Export process completed.")
            except Exception as e:
                QMessageBox.warning(self, "Export Error", f"Error exporting contacts: {e}")
        else:
            self.status_label.setText("Export cancelled.")

    def closeEvent(self, event):
        """Handle application close event."""
        reply = QMessageBox.question(self, 'Exit Application',
                                     "Are you sure you want to exit?",
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.Yes)
        if reply == QMessageBox.Yes:
            if self.connection:
                self.connection.close() # Close the database connection
            event.accept()
        else:
            event.ignore()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NameManagerApp()
    window.show()
    sys.exit(app.exec())