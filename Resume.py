import os

NAMES_FILE = "my_names.txt"


def load_names():
    names = []
    if os.path.exists(NAMES_FILE):
        try:
            with open(NAMES_FILE, "r") as file:
                for line in file:
                    names.append(line.strip())  # Read each line and remove whitespace
            print(f"Loaded {len(names)} names from {NAMES_FILE}.")
        except Exception as e:
            print(f"Error loading names from file: {e}")
            print("Starting with an empty list.")
    else:
        print(f"No existing file '{NAMES_FILE}' found. Starting with an empty list.")
    return names


def save_names(names_list):
    try:
        with open(
            NAMES_FILE, "w"
        ) as file:  # 'w' mode will overwrite the file if it exists
            for name in names_list:  
                file.write(name + "\n")
        print(f"Saved {len(names_list)} names to {NAMES_FILE}.")
    except Exception as e:
        print(f"Error saving names to file: {e}")


def display_names(names_list, message="Current names:"):
    """Displays the names in the provided list."""
    print(f"\n--- {message} ---")
    if names_list:
        # I will display sorted, but will not modify the main list for a simple display
        temp_sorted_names = sorted(names_list) 
        for index, item in enumerate(temp_sorted_names):
            print(f"{index+1}. {item}")
    else:
        print("No names in the list yet.")


Control = load_names()

# --Main Interface--
while True:
    try:
        User_input_str = input(
            "\nSelect an option (1-6):\n"
            "1. Enter names \n"
            "2. Search for a name \n"
            "3. List all names \n"
            "4. Delete names\n"
            "5. Modify names\n"
            "6. Exit \n"
            "   Your Option:"
        )
        User_input = int(User_input_str)

    except ValueError:
        print("Invalid input. Please enter a number between 1 and 6.")
        continue  

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        continue  # Ask again

    # ---- Get new names----
    if User_input == 1:
        while True:
            try:
                Num_str = input("How many new names do you want to enter?:")
                Num = int(Num_str)
                if Num <= 0:
                    print("Please enter a positive number.")
                    if Num == 0:
                        break
                    continue
                break
            except ValueError:
                print("Invalid Input. Please enter a whole number (e.g 1,2,3,4...)")
            except Exception as e:
                print("An unexpected error occured: {e}")

        initial_length_before_batch = len(Control)
        for i in range(Num):
            # This will number based on the total items *including* those being added
            # So if you had 15, and add 3, it would be 16, 17, 18
            User = input(
                f"Enter new name {initial_length_before_batch + i + 1}: "
            ).strip()
            Control.append(User)
            save_names(Control)  # should be called *after* this loop finishes

    if User_input == 2:
        if not Control:
            print("No names to search. Please add names first (Option 1).")
            continue

        print("\n--- Searching for a name ---")
        search_name = input(
            "Enter a name to search for (or type 'quit' to return to menu): "
        ).strip()

        while search_name.lower() != "quit":
            found = False
            for index, name in enumerate(Control):
                if name.lower() == search_name.lower():
                    print(f"{name} found at position {index+1} in the list!")
                    found = True
                    break
            if not found:
                print(f"{search_name} was not found.")
            search_name = input(
                "Enter another name to search for (or type 'quit' to return to menu): "
            ).strip()

    if User_input == 3:
        display_names(Control, "All names in the list (sorted):")

    if User_input == 4:
        if not Control:
            print("No names to delete. Please add names first (Option 1).")
            continue

        display_names(Control, "Names available for deletion (sorted):")

        remove = input(
            "Enter a name to delete (or type 'cancel' to return to menu)?: "
        ).strip()

        if remove.lower() == "cancel":
            print("---Deletion cancelled---")
            continue

        rev = []
        for i, name in enumerate(Control):
            if name.lower() == remove.lower():
                rev.append(i)

        if not rev:
            print(f"'{remove}' was not found in the list.")
        else:
            print(
                f"Found '{remove}' at position(s): {', '.join([str(idx + 1) for idx in rev])}"
            )
            confirmation = (
                input("Are you sure you want to delete this/these name(s)? (y/n): ")
                .strip()
                .lower()
            )

            if confirmation == "y":
                for index_to_remove in sorted(rev, reverse=True):
                    deleted_name = Control.pop(index_to_remove)
                    print(f"Deleted '{deleted_name}'.")
                save_names(Control)  # Save the updated list
                display_names(Control, "Names after deletion (sorted)")

            else:
                print("Deletion cancelled.")

    if User_input == 5:
        if not Control:
            print("No names to modify. Please add names first (Option 1).")
            continue

        display_names(Control, "Names available for modification (sorted):")

        update = input(
            "Enter a name to modify (or type 'cancel' to return to menu)?: "
        ).strip()

        if update.lower() == "cancel":
            print("---Modification cancelled---")
            continue

        up = [i for i, name in enumerate(Control) if name.lower() == update.lower()]
        
        # Find all indices of the name to modify (case-insensitive)
        if not up:
            print(f"'{update}' was not found in the list.")
        else:
            print(
                f"Found '{update}' at position(s): {', '.join([str(idx + 1) for idx in up])}"
            )

            # If multiple occurrences, let the user choose which one to modify
            if len(up) > 1:
                print("\nMultiple occurrences found. Which one would you like to modify?")
                for i, idx in enumerate(up):
                    print(f"{i+1}. Original position: {idx+1} (Name: '{Control[idx]}')")
            
                while True:
                    try:
                        choice_str = input("Enter the number corresponding to the name you want to modify: ")
                        choice = int(choice_str) - 1 # Convert to 0-based index for found_indices list
                        if 0 <= choice < len(up):
                            index_to_modify = up[choice]
                            break
                        else:
                            print("Invalid choice. Please enter a number from the list.")
                    except ValueError:
                        print("Invalid input. Please enter a number.")
            else: # Only one occurrence
                index_to_modify = up[0]
            
            # Now, get the new name and perform the modification
            new_name = input(f"Enter the new name for '{Control[index_to_modify]}': ").strip()
            
            old_name = Control[index_to_modify] # Store old name for print message
            Control[index_to_modify] = new_name
            
            print(f"Successfully modified '{old_name}' to '{new_name}' at position {index_to_modify + 1}.")
            
            save_names(Control)  # Save the updated list
            display_names(Control, "Names after modification (sorted)")

    if User_input == 6:
        save_names(Control)
        print("---Exiting Program. Goodbye!---")
        break
