import os
import time
import json
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from src.prompts import BATCH_CLASSIFIER_PROMPT, REVIEW_EXTRACTOR_PROMPT

load_dotenv()

def get_gemini_client() -> genai.Client:
    """
    Initializes and returns the official Gemini client.
    """
    if "GEMINI_API_KEY" not in os.environ:
        print("LLM Client Error: GEMINI_API_KEY not found in environment variables.")
        print("Please check your .env file.")
        raise ValueError("Missing GEMINI_API_KEY")
    
    return genai.Client()

def filter_relevant_reviews(df: pd.DataFrame, batch_size: int = 50) -> pd.DataFrame:
    """
    Iterates through the DataFrame in chunks, sends batches to Gemini for classification,
    and returns a filtered DataFrame containing only 'UTIL' reviews.
    """
    print("\n==================================================")
    print("[LLM CLIENT] STARTING BATCH FILTERING PROCESS")
    print("==================================================")
    
    client = get_gemini_client()
    model_name = 'gemini-2.5-flash-lite'
    
    total_rows = len(df)
    decisions = {}
    
    # Process the dataset in steps of batch_size (e.g., 50 by 50)
    for i in range(0, total_rows, batch_size):
        batch_df = df.iloc[i : i + batch_size]
        print(f"Processing batch: rows {i} to {i + len(batch_df) - 1}...")
        
        # Serialize only 'id' and 'Contenido' to JSON to minimize token consumption
        batch_data = []
        for idx, row in batch_df.iterrows():
            batch_data.append({
                "id": int(idx),
                "texto": str(row['Contenido'])
            })
            
        batch_json_str = json.dumps(batch_data, ensure_ascii=False)
        
        # Injected formatting into our prompt template
        formatted_prompt = BATCH_CLASSIFIER_PROMPT.format(batch_json_str=batch_json_str)
        
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=formatted_prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1  
                )
            )
            
            response_json = json.loads(response.text)
            
            for key, val in response_json.items():
                decisions[int(key)] = str(val).strip().upper()
                
        except Exception as e:
            print(f"Error processing batch starting at index {i}: {e}")
            print("Skipping batch. Affected rows will default to 'IRRELEVANTE' for safety.")
            
        # Wait 13 seconds between requests to remain safely under the free tier RPM limit
        if i + batch_size < total_rows:
            print("⏱️ Rate Limit Safeguard: Sleeping for 13 seconds before the next batch...")
            time.sleep(13)
            
    df_processed = df.copy()
    df_processed['llm_filter'] = df_processed.index.map(decisions).fillna('IRRELEVANTE')
    
    print("\n==================================================")
    print("[LLM CLIENT] PHASE 2 RESULTS SUMMARY")
    print("==================================================")
    print("AI Classification Distribution:")
    print(df_processed['llm_filter'].value_counts())
    
    df_filtered_final = df_processed[df_processed['llm_filter'] == 'UTIL'].copy().reset_index(drop=True)
    print(f"Successfully reduced dataset from {total_rows} to {len(df_filtered_final)} useful reviews.")
    
    return df_filtered_final

def extract_insights_to_json(df: pd.DataFrame, max_reviews_to_process: int = 15) -> list:
    """
    Takes the filtered DataFrame, iterates through the top useful reviews,
    extracts entities using Gemini, merges them with the original 'Valoración' field,
    and returns a list of dictionaries in the final required JSON structure (Step 3).
    """
    print("\n==================================================")
    print("[LLM CLIENT] STARTING INSIGHTS EXTRACTION PROCESS")
    print("==================================================")
    
    client = get_gemini_client()
    model_name = 'gemini-2.5-flash'
    
    final_results = []
    
    df_slice = df.head(max_reviews_to_process)
    print(f"Selected {len(df_slice)} reviews for final structured extraction.")
    
    for idx, row in df_slice.iterrows():
        print(f"Extracting insights from review ID: {idx}...")
        
        formatted_prompt = REVIEW_EXTRACTOR_PROMPT.format(review_text=str(row['Contenido']))
        
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=formatted_prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2  
                )
            )
            
            extracted_data = json.loads(response.text)
            
            extracted_data["Id"] = str(idx)
            extracted_data["Recomendado"] = str(row['Valoración'])
            
            final_results.append(extracted_data)
            
        except Exception as e:
            print(f"Error extracting insights for row {idx}: {e}")
            
        if idx < len(df_slice) - 1:
            print("Rate Limit Safeguard: Sleeping for 13 seconds before next extraction...")
            time.sleep(13)
            
    return final_results