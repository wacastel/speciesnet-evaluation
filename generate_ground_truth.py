import json
import csv

def convert_lila_json_to_csv(lila_json_path, output_csv_path):
    print(f"Loading metadata from {lila_json_path}...")
    try:
        with open(lila_json_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {lila_json_path}. Please ensure it is in the same directory.")
        return

    # 1. Map category IDs to species names
    # This creates a lookup dictionary for fast referencing
    categories = {cat['id']: cat['name'].lower() for cat in data.get('categories', [])}
    
    # 2. Map image IDs to filenames
    # LILA BC file_names often include directory paths. We strip them to match our script's format.
    images = {}
    for img in data.get('images', []):
        full_path = img['file_name']
        filename = full_path.split('/')[-1] if '/' in full_path else full_path.split('\\')[-1]
        images[img['id']] = filename
        
    # 3. Match annotations to images
    image_labels = {}
    for ann in data.get('annotations', []):
        img_id = ann['image_id']
        cat_id = ann['category_id']
        
        if img_id in images and cat_id in categories:
            species_name = categories[cat_id]
            
            # Translate LILA BC's 'empty' to 'blank' to match SpeciesNet conventions
            if species_name == 'empty':
                species_name = 'blank'
                
            # If an image has multiple subjects, we capture the first recognized animal
            if species_name != 'blank': 
                image_labels[images[img_id]] = species_name
            elif images[img_id] not in image_labels:
                image_labels[images[img_id]] = 'blank'

    # 4. Write out the final CSV
    print(f"Writing {len(image_labels)} labels to {output_csv_path}...")
    with open(output_csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['filename', 'true_species'])
        for filename, species in image_labels.items():
            writer.writerow([filename, species])
            
    print("Ground truth CSV generation complete!")

if __name__ == "__main__":
    # Point this to the JSON file you downloaded from LILA BC
    convert_lila_json_to_csv('felidae_conservation_fund_2020_2025.json', 'ground_truth.csv')
