import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# 1. Translation Dictionary
# Map SpeciesNet's specific terms to LILA BC's general terms for the specific animals
LABEL_MAPPING = {
    "northern raccoon": "raccoon",
    "american black bear": "black bear",
    "wild turkey": "turkey",
    "eastern gray squirrel": "eastern grey squirrel",
    "western gray squirrel": "western grey squirrel",
    "grey fox": "gray fox",
    "domestic cattle": "cattle",
    "domestic cat": "cat family" 
}

def evaluate_and_plot(predictions_file, ground_truth_file, output_plot_path="confusion_matrix_option_b.png", output_report_path="classification_report.csv"):
    with open(predictions_file, 'r') as f:
        data = json.load(f)
        
    pred_data = []
    for item in data.get('predictions', []):
        file_path = item.get('filepath', '')
        filename = file_path.split('/')[-1] if '/' in file_path else file_path.split('\\')[-1]
        
        pred_string = item.get('prediction', '')
        if pred_string:
            pred_species = pred_string.split(';')[-1].strip().lower()
            
            # Apply translation mapping
            pred_species = LABEL_MAPPING.get(pred_species, pred_species)
        else:
            pred_species = 'blank'
            
        pred_data.append({
            'filename': filename,
            'predicted_species': pred_species
        })
            
    df_preds = pd.DataFrame(pred_data)
    
    df_gt = pd.read_csv(ground_truth_file)
    df_gt['true_species'] = df_gt['true_species'].astype(str).str.lower()
    
    # --- OPTION B: FILTERING OUT VAGUE LABELS ---
    # We drop any ground truth label that contains these broad taxonomic terms
    forbidden_words = ['unknown', 'species', 'family', 'order', ' or ', 'prey', 'no cv result']
    exact_drop_words = ['animal', 'bird', 'mammal', 'reptile', 'invertebrate', 'owl', 'rabbit', 'rodent', 'bat', 'blank']
    
    # 1. Drop if it contains forbidden substrings
    for word in forbidden_words:
        df_gt = df_gt[~df_gt['true_species'].str.contains(word, na=False)]
        
    # 2. Drop exact vague matches
    df_gt = df_gt[~df_gt['true_species'].isin(exact_drop_words)]
    
    # Merge datasets
    df_merged = pd.merge(df_gt, df_preds, on='filename', how='inner')

    y_true = df_merged['true_species']
    y_pred = df_merged['predicted_species']
    
    # --- CONSOLE REPORT & CSV EXPORT ---
    print("\n=== SpeciesNet Classification Report (Option B) ===")
    
    # Print the standard string version to the terminal
    print(classification_report(y_true, y_pred, zero_division=0))
    overall_accuracy = accuracy_score(y_true, y_pred)
    print(f"Overall Accuracy: {overall_accuracy:.2f}\n")
    
    # Get the dictionary version, convert to DataFrame, and save to CSV
    report_dict = classification_report(y_true, y_pred, zero_division=0, output_dict=True)
    report_df = pd.DataFrame(report_dict).transpose()
    
    # Round the metrics to 3 decimal places for a cleaner spreadsheet
    report_df = report_df.round(3)
    
    # Save to CSV
    report_df.to_csv(output_report_path)
    print(f"Metrics CSV saved to {output_report_path}")
    
    # --- VISUALIZATION ---
    valid_labels = sorted(df_gt['true_species'].unique())
    cm = confusion_matrix(y_true, y_pred, labels=valid_labels)
    
    plt.figure(figsize=(14, 12)) 
    sns.heatmap(cm, annot=False, cmap='Blues', 
                xticklabels=valid_labels, yticklabels=valid_labels)
    
    plt.title('SpeciesNet Evaluation: High-Confidence Specific Animals', pad=20, fontsize=16)
    plt.xlabel('Predicted Species (Standardized)', labelpad=15, fontsize=12)
    plt.ylabel('True Species (LILA BC)', labelpad=15, fontsize=12)
    
    plt.xticks(rotation=90, ha='center', fontsize=9)
    plt.yticks(fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_plot_path, dpi=300)
    print(f"Plot saved to {output_plot_path}")

if __name__ == "__main__":
    evaluate_and_plot('predictions.json', 'ground_truth.csv')
