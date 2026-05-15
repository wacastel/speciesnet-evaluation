# SpeciesNet Evaluation Images Guide

This guide provides instructions on how to acquire, manage, and verify camera trap images from the Bay Area for testing a local implementation of SpeciesNet. The dataset used is the **Felidae Conservation Fund 2020-2025** dataset, hosted by LILA BC.

---

## 1. Where to Find the Metadata

Before downloading any images, you must obtain the dataset's metadata file. This JSON file contains the URLs, categories, and annotations for the hundreds of thousands of images in the dataset.

1. Navigate to the official dataset page on LILA BC:
   [Felidae Conservation Fund 2020-2025 Dataset](https://lila.science/datasets/felidae-conservation-fund-2020-2025/)
2. Scroll down to the **Downloading the data** section.
3. Download the **Metadata** JSON file and save it to your project directory. 
4. Ensure the file is named `felidae_conservation_fund_2020_2025.json` (or update the filename in the scripts below to match).

---

## 2. How to Download the Images

We use a custom Python script to parse the metadata and download a random, stratified sample of images. The script evenly distributes the sample across all available species categories to ensure a robust test dataset.

### Prerequisites
You will need the `tqdm` library for the download progress bar.
```bash
pip install tqdm
```

### The Download Script (`get_felidae_images.py`)
Save the following code as `get_felidae_images.py` and run it using `python get_felidae_images.py`. By default, it will download 1,500 images into a folder named `speciesnet_eval_images`.

```python
import os
import json
import random
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

def download_image(image_info, output_dir):
    try:
        url = image_info.get('file_name', '') 
        if not url.startswith('http'):
            base_url = "[https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae-conservation-fund/](https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae-conservation-fund/)"
            url = base_url + url
            
        filename = os.path.basename(url)
        output_path = os.path.join(output_dir, filename)
        
        if not os.path.exists(output_path):
            urllib.request.urlretrieve(url, output_path)
        return True
    except Exception as e:
        return f"Failed to download {image_info.get('id')}: {e}"

def get_bay_area_sample(metadata_json_path, output_dir, sample_size=1500):
    os.makedirs(output_dir, exist_ok=True)
    
    existing_files = set(os.listdir(output_dir))
    print(f"Found {len(existing_files)} existing images in '{output_dir}'.")
    
    print(f"Loading metadata from {metadata_json_path}...")
    with open(metadata_json_path, 'r') as f:
        data = json.load(f)
        
    images = {img['id']: img for img in data['images']}
    annotations = data.get('annotations', [])
    categories = data.get('categories', [])
    
    images_by_category = {}
    for ann in annotations:
        cat_id = ann['category_id']
        img_id = ann['image_id']
        
        if img_id in images:
            img_data = images[img_id]
            filename = os.path.basename(img_data.get('file_name', ''))
            
            if filename in existing_files:
                continue
                
            if cat_id not in images_by_category:
                images_by_category[cat_id] = []
            images_by_category[cat_id].append(img_data)
            
    target_per_category = sample_size // len(categories) if categories else sample_size
    sampled_images = []
    
    for cat_id, imgs in images_by_category.items():
        unique_imgs = list({img['id']: img for img in imgs}.values())
        sampled = random.sample(unique_imgs, min(target_per_category, len(unique_imgs)))
        sampled_images.extend(sampled)
        
    remaining = sample_size - len(sampled_images)
    if remaining > 0:
        sampled_ids = {img['id'] for img in sampled_images}
        all_unselected = []
        for imgs in images_by_category.values():
            for img in imgs:
                if img['id'] not in sampled_ids:
                    all_unselected.append(img)
                    sampled_ids.add(img['id']) 
        sampled_images.extend(random.sample(all_unselected, min(remaining, len(all_unselected))))
        
    if len(sampled_images) == 0:
        print("No new images available to download!")
        return

    errors = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(download_image, img, output_dir): img for img in sampled_images}
        for future in tqdm(as_completed(futures), total=len(sampled_images), desc="Downloading", unit="img"):
            result = future.result()
            if result is not True:
                errors.append(result)
                
    if errors:
        print("\nEncountered errors during download:")
        for error in errors[:10]:
            print(error)
            
    print("\nDownload process complete. Ready for inference!")

if __name__ == "__main__":
    METADATA_FILE = "./felidae_conservation_fund_2020_2025.json" 
    OUTPUT_DIRECTORY = "./speciesnet_eval_images"
    get_bay_area_sample(METADATA_FILE, OUTPUT_DIRECTORY, sample_size=1500)
```

---

## 3. How to Count the Results

To verify your download and see the exact breakdown of file types in your dataset, use the directory inspection script.

### The Inspection Script (`count_images.py`)
Save the following code as `count_images.py` and run it using `python count_images.py`.

```python
import os
from collections import Counter
from pathlib import Path

def inspect_image_directory(directory_path):
    target_dir = Path(directory_path)
    
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"Error: Invalid directory '{directory_path}'.")
        return

    extension_counts = Counter()
    total_files = 0
    
    for file_path in target_dir.iterdir():
        if file_path.is_file():
            total_files += 1
            ext = file_path.suffix.lower() or "no_extension"
            extension_counts[ext] += 1

    print(f"Directory Inspected: {target_dir.resolve()}")
    print("-" * 40)
    print(f"Total Files Found: {total_files}")
    
    if total_files > 0:
        print("\nBreakdown by File Type:")
        for ext, count in extension_counts.most_common():
            print(f"  {ext}: {count} images")

if __name__ == "__main__":
    DIRECTORY_TO_INSPECT = "./speciesnet_eval_images"
    inspect_image_directory(DIRECTORY_TO_INSPECT)
```

---

## 4. How to Download More Images

The download script (`get_felidae_images.py`) is designed to be **state-aware**. 

If you want to expand your dataset to have more than 1,500 images:
1. Simply run `python get_felidae_images.py` again.
2. The script will automatically scan the `speciesnet_eval_images` folder to see what you already have.
3. It will strictly exclude any previously downloaded images from its selection pool.
4. It will then select and download a **fresh batch of 1,500 completely new images**.

You can repeat this process as many times as you like to continue growing your evaluation dataset!