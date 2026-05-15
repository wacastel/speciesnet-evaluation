import os
import json
import random
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

def download_image(image_info, output_dir):
    """Downloads a single image from a URL."""
    try:
        url = image_info.get('file_name', '') 
        
        if not url.startswith('http'):
            base_url = "https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae-conservation-fund/"
            url = base_url + url
            
        filename = os.path.basename(url)
        output_path = os.path.join(output_dir, filename)
        
        # Only download if the file doesn't already exist locally
        if not os.path.exists(output_path):
            urllib.request.urlretrieve(url, output_path)
            
        return True
    except Exception as e:
        return f"Failed to download {image_info.get('id')}: {e}"

def get_bay_area_sample(metadata_json_path, output_dir, sample_size=1500):
    """Parses LILA BC metadata and downloads a stratified sample of NEW images."""
    os.makedirs(output_dir, exist_ok=True)
    
    existing_files = set(os.listdir(output_dir))
    print(f"Found {len(existing_files)} existing images in '{output_dir}'.")
    
    print(f"Loading metadata from {metadata_json_path}...")
    with open(metadata_json_path, 'r') as f:
        data = json.load(f)
        
    images = {img['id']: img for img in data['images']}
    annotations = data.get('annotations', [])
    categories = data.get('categories', [])
    
    # Group images by category, EXCLUDING already downloaded ones
    images_by_category = {}
    for ann in annotations:
        cat_id = ann['category_id']
        img_id = ann['image_id']
        
        if img_id in images:
            img_data = images[img_id]
            filename = os.path.basename(img_data.get('file_name', ''))
            
            # Skip this image if it is already in our folder
            if filename in existing_files:
                continue
                
            if cat_id not in images_by_category:
                images_by_category[cat_id] = []
            images_by_category[cat_id].append(img_data)
            
    print(f"Found {len(categories)} categories with available new images.")
    
    # Stratify the sample evenly across available categories
    target_per_category = sample_size // len(categories) if categories else sample_size
    sampled_images = []
    
    for cat_id, imgs in images_by_category.items():
        unique_imgs = list({img['id']: img for img in imgs}.values())
        sampled = random.sample(unique_imgs, min(target_per_category, len(unique_imgs)))
        sampled_images.extend(sampled)
        
    # Fill remaining quota if categories didn't perfectly divide
    remaining = sample_size - len(sampled_images)
    if remaining > 0:
        # OPTIMIZATION: Use a set for O(1) lookups to prevent hanging
        sampled_ids = {img['id'] for img in sampled_images}
        all_unselected = []
        
        for imgs in images_by_category.values():
            for img in imgs:
                # Instant check, and we add to the set to prevent duplicates
                # if an image has multiple category annotations
                if img['id'] not in sampled_ids:
                    all_unselected.append(img)
                    sampled_ids.add(img['id']) 
                    
        sampled_images.extend(random.sample(all_unselected, min(remaining, len(all_unselected))))
        
    print(f"Selected {len(sampled_images)} NEW images. Starting download...")
    
    if len(sampled_images) == 0:
        print("No new images available to download!")
        return

    errors = []
    
    # Download concurrently using tqdm for the progress bar
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(download_image, img, output_dir): img for img in sampled_images}
        
        for future in tqdm(as_completed(futures), total=len(sampled_images), desc="Downloading", unit="img"):
            result = future.result()
            if result is not True:
                errors.append(result)
                
    if errors:
        print("\nEncountered the following errors during download:")
        for error in errors[:10]:
            print(error)
        if len(errors) > 10:
            print(f"...and {len(errors) - 10} more errors.")
            
    print("\nDownload process complete. Ready for inference!")

if __name__ == "__main__":
    METADATA_FILE = "./felidae_conservation_fund_2020_2025.json" 
    OUTPUT_DIRECTORY = "./speciesnet_eval_images"
    
    get_bay_area_sample(METADATA_FILE, OUTPUT_DIRECTORY, sample_size=1500)
