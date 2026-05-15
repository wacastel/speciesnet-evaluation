import os
from collections import Counter
from pathlib import Path

def inspect_image_directory(directory_path):
    """
    Scans a directory, counts total files, and provides a breakdown 
    of file extensions.
    """
    target_dir = Path(directory_path)
    
    if not target_dir.exists():
        print(f"Error: The directory '{directory_path}' does not exist.")
        return
    
    if not target_dir.is_dir():
        print(f"Error: '{directory_path}' is not a directory.")
        return

    extension_counts = Counter()
    total_files = 0
    
    # Iterate through all items in the directory
    for file_path in target_dir.iterdir():
        if file_path.is_file():
            total_files += 1
            
            # Extract the extension and convert to lowercase (e.g., '.JPG' -> '.jpg')
            ext = file_path.suffix.lower()
            
            # Handle files with no extension
            if not ext:
                ext = "no_extension"
                
            extension_counts[ext] += 1

    # Output the results
    print(f"Directory Inspected: {target_dir.resolve()}")
    print("-" * 40)
    print(f"Total Files Found: {total_files}")
    
    if total_files > 0:
        print("\nBreakdown by File Type:")
        # most_common() returns a list sorted by highest count
        for ext, count in extension_counts.most_common():
            print(f"  {ext}: {count} images")
    else:
        print("\nThe directory is completely empty.")

if __name__ == "__main__":
    # Update this path if your images are stored elsewhere
    DIRECTORY_TO_INSPECT = "./speciesnet_eval_images"
    
    inspect_image_directory(DIRECTORY_TO_INSPECT)
