import os
import PySimpleGUI as sg

NAMES_FILE = "my_names.txt"


def load_names():
    names = []
    if os.path.exists(NAMES_FILE):
        try:
            with open(NAMES_FILE, "r") as file:
                for line in file:
                    names.append(line.strip())
            sg.popup_ok(f"Loaded {len(names)} names from {NAMES_FILE}.", title="Load Names")
        except Exception as e:
            sg.popup_ok(f"Error loading names from file: {e}\nStarting with an empty list.", title="Loading Error")
    else:
        sg.popup_ok(f"No existing file '{NAMES_FILE}' found. Starting with an empty list.", title="File Not Found")
    return names


def save_names(names_list):
    try:
        with open(NAMES_FILE, "w") as file:
            for name in names_list:
                file.write(name + "\n")
        sg.popup_ok(f"Saved {len(names_list)} names to {NAMES_FILE}.", title="Save Names")
    except Exception as e:
        sg.popup_ok(f"Error saving names to file: {e}", title="Saving Error")


def get_names_listbox_data(names_list):
    """Prepares the list of names for display in the Listbox, sorted with numbers."""
    if not names_list:
        return []
    # Sort case-insensitively for display
    temp_sorted_names = sorted(names_list, key=str.lower)
    return [f"{i+1}. {name}" for i, name in enumerate(temp_sorted_names)]

def remove_duplicates(names_list):
    """Removes duplicate names, preserving original order as much as possible by using a set."""
    seen = set()
    unique_names = []
    for name in names_list:
        if name.lower() not in seen:
            unique_names.append(name)
            seen.add(name.lower())
    return unique_names

def export_names_to_file(names_list):
    """Allows user to select a file to export names to."""
    if not names_list:
        sg.popup_ok("No names to export.", title="Export Names")
        return

    # Prompt user for a save location and filename
    filename = sg.popup_get_file('Save names to', save_as=True, no_window=True,
                                  file_types=(("Text Files", "*.txt"), ("All Files", "*.*")),
                                  default_extension=".txt")
    if filename:
        try:
            with open(filename, 'w') as f:
                for name in names_list:
                    f.write(name + '\n')
            sg.popup_ok(f"Names exported successfully to:\n{filename}", title="Export Successful")
        except Exception as e:
            sg.popup_error(f"Error exporting names: {e}", title="Export Error")
    else:
        sg.popup_ok("Export cancelled.", title="Export Names")


# --- Main Application Logic ---

Control = load_names()

# --- PySimpleGUI Layout ---
# ***** CHANGE THIS LINE FOR A DIFFERENT THEME *****
sg.theme('DarkBlue3') # A popular dark theme

# Left column for actions
left_col = [
    [sg.Button('Add Names', key='-ADD-')],
    [sg.Button('Search Name', key='-SEARCH-')],
    [sg.Button('List All Names', key='-LIST-')],
    [sg.Button('Delete Name', key='-DELETE-')],
    [sg.Button('Modify Name', key='-MODIFY-')],
    [sg.HSep()],
    [sg.Button('Filter Names', key='-FILTER-')],
    [sg.Button('Show Statistics', key='-STATS-')],
    [sg.Button('Remove Duplicates', key='-REMOVE_DUPLICATES-')],
    [sg.Button('Export Names', key='-EXPORT-')],
    [sg.HSep()],
    [sg.Button('Exit', key='-EXIT-', button_color=('white', 'red'))],
]

# Right column for display and input
right_col = [
    [sg.Text("Manage Your Names", font=("Helvetica", 16, "bold"))],
    [sg.Listbox(values=get_names_listbox_data(Control),
                size=(40, 15),
                key='-NAMELIST-',
                enable_events=True,
                select_mode=sg.LISTBOX_SELECT_MODE_SINGLE)],
    [sg.Text("Selected Name:"), sg.Input(key='-SELECTEDNAME-', enable_events=True, size=(30,1))],
    [sg.Text("", size=(40, 1), key='-STATUS-MSG-', text_color='yellow')], # Changed text color for dark theme visibility
]

layout = [
    [sg.Column(left_col), sg.VSeparator(), sg.Column(right_col)],
]

window = sg.Window('Name Management System', layout, finalize=True)

# Update the listbox initially
window['-NAMELIST-'].update(values=get_names_listbox_data(Control))

# --- Event Loop ---
while True:
    event, values = window.read()

    if event == sg.WIN_CLOSED or event == '-EXIT-':
        save_names(Control)
        break

    if event == '-NAMELIST-':
        if values['-NAMELIST-']:
            selected_display_text = values['-NAMELIST-'][0]
            selected_name = selected_display_text.split('. ', 1)[1]
            window['-SELECTEDNAME-'].update(selected_name)
        else:
            window['-SELECTEDNAME-'].update('')

    # --- Add Names ---
    if event == '-ADD-':
        num_str = sg.popup_get_text("How many new names do you want to enter?", "Add Names")
        if num_str is None:
            continue
        try:
            num_to_add = int(num_str)
            if num_to_add <= 0:
                sg.popup_ok("Please enter a positive number.", title="Add Names Warning")
                continue

            new_names_batch = []
            for i in range(num_to_add):
                name = sg.popup_get_text(f"Enter new name {i+1} of {num_to_add}:", "Add Names").strip()
                if name is None:
                    break
                if name:
                    if name.lower() in [n.lower() for n in Control]:
                        response = sg.popup_yes_no(f"'{name}' already exists in the list. Do you want to add it anyway?", title="Duplicate Name Found")
                        if response == 'No':
                            continue
                    new_names_batch.append(name)
            
            if new_names_batch:
                Control.extend(new_names_batch)
                save_names(Control)
                window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
                window['-STATUS-MSG-'].update(f"Added {len(new_names_batch)} name(s).")

        except ValueError:
            sg.popup_ok("Invalid input. Please enter a whole number.", title="Input Error")
        except Exception as e:
            sg.popup_ok(f"An unexpected error occurred: {e}", title="Error")

    # --- Search Name ---
    if event == '-SEARCH-':
        if not Control:
            sg.popup_ok("No names to search. Please add names first.", title="Search")
            continue

        search_name = sg.popup_get_text("Enter a name to search for:", "Search Name")
        if search_name is None:
            continue
        
        search_name = search_name.strip()
        found_indices = [i for i, name in enumerate(Control) if name.lower() == search_name.lower()]

        if found_indices:
            positions = [str(idx + 1) for idx in found_indices]
            sg.popup_ok(f"'{search_name}' found at position(s): {', '.join(positions)}.", title="Search Result")
            window['-STATUS-MSG-'].update(f"Found '{search_name}'.")
        else:
            sg.popup_ok(f"'{search_name}' was not found.", title="Search Result")
            window['-STATUS-MSG-'].update(f"'{search_name}' not found.")

    # --- List All Names ---
    if event == '-LIST-':
        if not Control:
            sg.popup_ok("No names in the list yet.", title="List Names")
            window['-STATUS-MSG-'].update("List is empty.")
        else:
            window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
            window['-STATUS-MSG-'].update(f"Displaying {len(Control)} names.")

    # --- Delete Name ---
    if event == '-DELETE-':
        if not Control:
            sg.popup_ok("No names to delete. Please add names first.", title="Delete Name")
            continue

        name_to_delete = values['-SELECTEDNAME-'].strip()

        if not name_to_delete:
            sg.popup_ok("Please select a name from the list or type it in the 'Selected Name' field to delete.", title="Delete Warning")
            continue
        
        indices_to_delete = [i for i, name in enumerate(Control) if name.lower() == name_to_delete.lower()]

        if not indices_to_delete:
            sg.popup_ok(f"'{name_to_delete}' was not found in the list.", title="Delete Name")
            window['-STATUS-MSG-'].update(f"'{name_to_delete}' not found for deletion.")
            continue

        if sg.popup_yes_no(f"Are you sure you want to delete all occurrences of '{name_to_delete}'?", title="Confirm Deletion") == 'Yes':
            deleted_count = 0
            for index_to_remove in sorted(indices_to_delete, reverse=True):
                Control.pop(index_to_remove)
                deleted_count += 1
            
            save_names(Control)
            window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
            window['-SELECTEDNAME-'].update('')
            window['-STATUS-MSG-'].update(f"Successfully deleted {deleted_count} occurrence(s) of '{name_to_delete}'.")
        else:
            sg.popup_ok("Deletion cancelled.", title="Delete Name")
            window['-STATUS-MSG-'].update("Deletion cancelled.")

    # --- Modify Name ---
    if event == '-MODIFY-':
        if not Control:
            sg.popup_ok("No names to modify. Please add names first.", title="Modify Name")
            continue

        name_to_modify = values['-SELECTEDNAME-'].strip()

        if not name_to_modify:
            sg.popup_ok("Please select a name from the list or type it in the 'Selected Name' field to modify.", title="Modify Warning")
            continue

        found_indices = [i for i, name in enumerate(Control) if name.lower() == name_to_modify.lower()]

        if not found_indices:
            sg.popup_ok(f"'{name_to_modify}' was not found in the list.", title="Modify Name")
            window['-STATUS-MSG-'].update(f"'{name_to_modify}' not found for modification.")
            continue

        index_to_modify = -1
        if len(found_indices) > 1:
            display_choices = [f"Original position: {idx+1} (Name: '{Control[idx]}')" for idx in found_indices]
            choice_text = sg.popup_get_text("Multiple occurrences found. Enter the number corresponding to the name you want to modify:\n\n" + '\n'.join(display_choices),
                                            title="Choose Name to Modify")
            if choice_text is None:
                continue
            try:
                choice_num = int(choice_text)
                if 1 <= choice_num <= len(found_indices):
                    index_to_modify = found_indices[choice_num - 1]
                else:
                    sg.popup_ok("Invalid choice. Modification cancelled.", title="Choice Error")
                    continue
            except ValueError:
                sg.popup_ok("Invalid input. Please enter a number. Modification cancelled.", title="Input Error")
                continue
        else:
            index_to_modify = found_indices[0]
        
        current_name = Control[index_to_modify]
        new_name = sg.popup_get_text(f"Enter the new name for '{current_name}':",
                                     title="Enter New Name",
                                     default_text=current_name)
        
        if new_name is None:
            continue
        
        new_name = new_name.strip()
        if not new_name:
            sg.popup_ok("New name cannot be empty. Modification cancelled.", title="Input Warning")
            continue

        old_name = Control[index_to_modify]
        Control[index_to_modify] = new_name
        
        save_names(Control)
        window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
        window['-SELECTEDNAME-'].update('')
        window['-STATUS-MSG-'].update(f"Successfully modified '{old_name}' to '{new_name}'.")

    # --- Filter Names ---
    if event == '-FILTER-':
        if not Control:
            sg.popup_ok("No names to filter. Please add names first.", title="Filter Names")
            continue

        filter_text = sg.popup_get_text("Enter text to filter names (e.g., 'john', 'smith'):", "Filter Names")
        if filter_text is None:
            window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
            window['-STATUS-MSG-'].update("Filter cancelled. Displaying all names.")
            continue
        
        filter_text = filter_text.strip()
        if not filter_text:
            sg.popup_ok("No filter text entered. Displaying all names.", title="Filter Names")
            window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
            window['-STATUS-MSG-'].update("Filter cleared. Displaying all names.")
            continue

        filtered_names = [name for name in Control if filter_text.lower() in name.lower()]
        
        if filtered_names:
            sg.popup_ok(f"Displaying {len(filtered_names)} filtered names.", title="Filter Result")
            window['-NAMELIST-'].update(values=get_names_listbox_data(filtered_names))
            window['-STATUS-MSG-'].update(f"Filtered for '{filter_text}'. ({len(filtered_names)} results)")
        else:
            sg.popup_ok(f"No names found matching '{filter_text}'. Displaying all names.", title="Filter Result")
            window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
            window['-STATUS-MSG-'].update(f"No results for '{filter_text}'.")
            
    # --- Show Statistics ---
    if event == '-STATS-':
        if not Control:
            sg.popup_ok("No names to calculate statistics for. Please add names first.", title="Name Statistics")
            continue
        
        total_names = len(Control)
        
        if total_names == 0:
            stats_msg = "No names in the list."
        else:
            name_lengths = [len(name) for name in Control]
            min_length = min(name_lengths)
            max_length = max(name_lengths)
            avg_length = sum(name_lengths) / total_names

            stats_msg = f"--- Name Statistics ---\n"
            stats_msg += f"Total Names: {total_names}\n"
            stats_msg += f"Shortest Name Length: {min_length}\n"
            stats_msg += f"Longest Name Length: {max_length}\n"
            stats_msg += f"Average Name Length: {avg_length:.2f}\n"

        sg.popup_ok(stats_msg, title="Name Statistics")
        window['-STATUS-MSG-'].update("Displayed name statistics.")

    # --- Remove Duplicates ---
    if event == '-REMOVE_DUPLICATES-':
        if not Control:
            sg.popup_ok("No names to remove duplicates from. Please add names first.", title="Remove Duplicates")
            continue
        
        initial_count = len(Control)
        unique_names = remove_duplicates(Control)
        
        if len(unique_names) == initial_count:
            sg.popup_ok("No duplicate names found in the list.", title="Remove Duplicates")
            window['-STATUS-MSG-'].update("No duplicates found.")
        else:
            response = sg.popup_yes_no(f"{initial_count - len(unique_names)} duplicate(s) found. Are you sure you want to remove them?", title="Confirm Remove Duplicates")
            if response == 'Yes':
                Control[:] = unique_names
                save_names(Control)
                window['-NAMELIST-'].update(values=get_names_listbox_data(Control))
                window['-STATUS-MSG-'].update(f"Removed {initial_count - len(unique_names)} duplicate(s).")
            else:
                sg.popup_ok("Removal of duplicates cancelled.", title="Remove Duplicates")
                window