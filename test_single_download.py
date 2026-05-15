import os
import urllib.request
import urllib.error

def test_single_download():
    # The relative path from your terminal output
    image_path = "67/2021-12/169392781a8860abd38cf3ddd024a1898974ba529187836c47ce4ddd78b19dfb.jpg"
    filename = os.path.basename(image_path)
    
    # LILA BC datasets are usually nested in a folder named after the dataset
    potential_bases = [
        "https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae-conservation-fund-2020-2025/",
        "https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae-conservation-fund/",
        "https://lilawildlife.blob.core.windows.net/lila-wildlife/felidae/"
    ]
    
    print("Testing potential base URLs to resolve the 404 error...\n")
    
    for base in potential_bases:
        test_url = base + image_path
        print(f"Trying: {test_url}")
        
        try:
            urllib.request.urlretrieve(test_url, filename)
            print(f"\nSUCCESS! Image downloaded as: {filename}")
            print(f"The correct base URL is: {base}")
            return
        except urllib.error.HTTPError as e:
            print(f" -> Failed: HTTP Error {e.code}\n")
            
    print("Could not find the correct URL. The dataset might be hosted under a completely different container name.")

if __name__ == "__main__":
    test_single_download()
