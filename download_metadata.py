import os
import urllib.request
from tqdm import tqdm

class DownloadProgressBar(tqdm):
    def update_to(self, b=1, bsize=1, tsize=None):
        if tsize is not None:
            self.total = tsize
        self.update(b * bsize - self.n)

def download_metadata(url, output_dir="."):
    """Downloads the metadata JSON file with a progress bar."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Extract filename from URL or default to a standard name
    filename = os.path.basename(url)
    if not filename.endswith('.json'):
        filename = "felidae_metadata.json"
        
    output_path = os.path.join(output_dir, filename)
    
    print(f"Downloading metadata from {url}...")
    
    try:
        with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc=filename) as t:
            urllib.request.urlretrieve(url, filename=output_path, reporthook=t.update_to)
        print(f"\nSuccessfully downloaded to: {output_path}")
    except Exception as e:
        print(f"\nAn error occurred during download: {e}")

if __name__ == "__main__":
    # Paste the URL you copied from the LILA BC website here
    METADATA_URL = "https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae-conservation-fund/felidae_conservation_fund_2020_2025.zip" 
    
    # Specify where you want the file saved
    OUTPUT_DIRECTORY = "./test_metadata/" 
    
    if METADATA_URL != "PASTE_YOUR_COPIED_URL_HERE":
        download_metadata(METADATA_URL, OUTPUT_DIRECTORY)
    else:
        print("Please update the METADATA_URL variable with the link from LILA BC.")
