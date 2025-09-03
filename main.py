import os
import hashlib
import sys
from tqdm import tqdm

def calculate_hash(filepath, block_size=65536):
    """
    Calculates the hash of a file.
    Reads the file in chunks to handle large files efficiently.
    """
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while True:
                data = f.read(block_size)
                if not data:
                    break
                sha256.update(data)
        return sha256.hexdigest()
    except IOError:
        # File might be inaccessible (e.g., permission error)
        return None




def find_duplicate_files(folder_path):
    """
    Finds all duplicate files in a given folder and its subfolders.
    """
    if not os.path.isdir(folder_path):
        print(f"Error: Provided path '{folder_path}' is not a valid directory.")
        return {}

    file_hashes = {}
    duplicates = {}

    print("\nScanning files, this might take a while for large directories...")

    # Collect all file paths first
    all_files = []
    for dirpath, _, filenames in os.walk(folder_path):
        for filename in filenames:
            all_files.append(os.path.join(dirpath, filename))

    # Show progress bar while processing files
    for file_path in tqdm(all_files, desc="Processing files", unit="file"):
        # Calculate file hash
        file_hash = calculate_hash(file_path)

        if file_hash:
            if file_hash in file_hashes:
                if file_hash not in duplicates:
                    duplicates[file_hash] = [file_hashes[file_hash]]
                duplicates[file_hash].append(file_path)
            else:
                file_hashes[file_hash] = file_path

    return duplicates



def display_duplicates(duplicates):
    """
    Prints the found duplicate files to the console.
    """
    if not duplicates:
        print("\nNo duplicate files found!")
        return

    print("\n--- Found Duplicate Files ---")
    group_count = 1
    for file_hash, file_paths in duplicates.items():
        print(f"\nGroup {group_count}: (Hash: {file_hash[:10]}...)")
        # The first file is considered the "original"
        print(f"  [Original] {file_paths[0]}")
        for duplicate_path in file_paths[1:]:
            print(f"  [Duplicate] {duplicate_path}")
        group_count += 1
    print("\n-----------------------------")




def delete_duplicates(duplicates):
    if not duplicates:
        return

    total_deleted = 0
    confirm = input("\nAre you sure you want to delete these files? (yes/no): ").lower()

    if confirm == 'yes':
        print("\nDeleting files...")
        for file_paths in tqdm(duplicates.values(), desc="Deleting duplicates", unit="group"):
            for file_to_delete in file_paths[1:]:
                try:
                    os.remove(file_to_delete)
                    total_deleted += 1
                except OSError as e:
                    print(f"Error deleting {file_to_delete}: {e}")
        print(f"\nSuccessfully deleted {total_deleted} duplicate file(s).")
    else:
        print("\nDeletion cancelled. No files were changed.")



def main():
    """
    Main function to run the duplicate file cleaner.
    """
    print("--- Duplicate File Cleaner ---")
    print("This script will find and help you delete duplicate files in a folder.")


    if len(sys.argv) > 1:
        folder_to_scan = sys.argv[1]
    else:
        folder_to_scan = input("Enter the full path of the directory to scan: ")

    duplicates_found = find_duplicate_files(folder_to_scan)

    display_duplicates(duplicates_found)

    if duplicates_found:
        delete_duplicates(duplicates_found)


if __name__ == "__main__":
    main()
