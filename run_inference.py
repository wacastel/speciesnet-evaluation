import subprocess
import os

def run_speciesnet(image_dir, output_json):
    """
    Executes the SpeciesNet ensemble model on a local folder of images.
    """
    if not os.path.exists(image_dir):
        print(f"Error: Directory {image_dir} does not exist.")
        return

    command = [
        "python", "-m", "speciesnet.scripts.run_model",
        "--folders", image_dir,
        "--predictions_json", output_json
    ]
    
    print(f"Starting SpeciesNet inference on {image_dir}...")
    # This will automatically download the required model weights on the first run
    subprocess.run(command)
    print(f"Inference complete. Results saved to {output_json}")

if __name__ == "__main__":
    # Point this to your local folder of test images
    run_speciesnet("./speciesnet_eval_images", "predictions.json")
