import pandas as pd

def load_and_preprocess_data(csv_path: str = 'data/raw/videogames_reviews.csv') -> pd.DataFrame:
    """
    Loads the reviews dataset, performs a basic exploratory data analysis (EDA)
    in the console, and returns a DataFrame containing the Top 1000 longest comments.
    """
    try:
        data = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"EDA Module Error: File not found at '{csv_path}'.")
        raise

    print("==================================================")
    print("[EDA] ORIGINAL DATASET OVERVIEW")
    print("==================================================")
    print(f"• Original Shape: {data.shape}")
    print(f"• Columns: {list(data.columns)}")
    print(f"• Null values in 'Contenido': {data['Contenido'].isnull().sum()}")
    
    # Flexible handling of the binary target column name
    binary_col = 'Recomendado_binario' if 'Recomendado_binario' in data.columns else 'Recomendado binario'
    if binary_col in data.columns:
        print(f"• Class Distribution ({binary_col}):")
        print(data[binary_col].value_counts())

    print("\nSelecting the Top 1000 longest reviews...")
    
    # Drop rows where 'Contenido' is null and compute text length
    df_clean = data.dropna(subset=['Contenido']).copy()
    df_clean['char_length'] = df_clean['Contenido'].str.len()
    
    # Extract the 1000 longest reviews efficiently
    df_top_1000 = df_clean.nlargest(1000, 'char_length').reset_index(drop=True)
    
    # Drop residual index columns if present
    if 'Unnamed: 0' in df_top_1000.columns:
        df_top_1000 = df_top_1000.drop('Unnamed: 0', axis=1)
        
    print(f"[EDA] Sub-dataset of 1000 rows is ready. Minimum length: {df_top_1000['char_length'].min()} characters.")
    return df_top_1000