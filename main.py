import os
import json
from src.eda import load_and_preprocess_data
from src.llm_client import filter_relevant_reviews, extract_insights_to_json

def run_pipeline():
    """
    Orchestrates the entire AI Data Pipeline for video game reviews.
    Step 1: EDA & traditional data reduction (Pandas).
    Step 2: AI-driven batch filtering for quality assurance (Gemini 2.5 Flash Lite).
    Step 3: AI-driven entity and insight extraction (Gemini 2.5 Flash).
    """
    print("==================================================")
    print("STARTING VIDEOGAME REVIEWS ANALYSIS PIPELINE")
    print("==================================================\n")

    # -----------------------------------------------------------------
    # STEP 1: Traditional Data Engineering (EDA & Top 1000 Selection)
    # -----------------------------------------------------------------

    df_top_1000 = load_and_preprocess_data(csv_path='data/raw/videogames_reviews.csv')
    
    # -----------------------------------------------------------------
    # STEP 2: AI-Driven Batch Filtering 
    # -----------------------------------------------------------------

    df_useful_reviews = filter_relevant_reviews(df_top_1000, batch_size=50)
    
    if df_useful_reviews.empty:
        print("Pipeline Warning: No useful reviews were found during Phase 2. Exiting pipeline.")
        return

    # -----------------------------------------------------------------
    # STEP 3: Structured Insights Extraction (Step 3 of the Assignment)
    # -----------------------------------------------------------------

    final_insights_list = extract_insights_to_json(df_useful_reviews, max_reviews_to_process=12)

    # -----------------------------------------------------------------
    # STEP 4: Persisting Results (Data Storage)
    # -----------------------------------------------------------------

    output_dir = 'data/processed'
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, 'videogames_insights_final.json')
    
    print(f"\nSaving final structured results to '{output_file}'...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(final_insights_list, f, ensure_ascii=False, indent=2)
        print("[PIPELINE SUCCESS] Process completed! JSON structure is ready for evaluation.")
    except Exception as e:
        print(f"Pipeline Error writing output file: {e}")

    print("\n==================================================")
    print("PIPELINE EXECUTION FINISHED SUCCESSFULLY")
    print("==================================================")

if __name__ == "__main__":
    run_pipeline()