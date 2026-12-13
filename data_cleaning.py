'''
Data Cleaning file takes input file, studies the data, and performs cleaning operations.
Then saves the cleaned data in a different csv file.
'''


import pandas as pd
import ast

def stats(df: pd.DataFrame, state: str):
    '''
    Prints statistics for the given DataFrame.
    '''
    print(f"======Stats for {state} dataset======")
    print(f"Number of songs: {len(df)}")
    print(f"{len(df.columns)} Columns: {list(df.columns)}")
    schema_summary = pd.DataFrame({
        "Dtype": df.dtypes.astype(str),
        "Non-Null": df.notnull().sum(),
        "Nulls": df.isnull().sum(),
        "Unique Values": df.nunique(),
    })
    print("\n" + "=" * 60)
    print(F"SCHEMA SUMMARY:")
    print(schema_summary.to_string())
    
    """Prints detailed value distributions, sample rows, and DHT key diagnostics."""
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 1000)
    
    metallica_tracks = df[df["artists"] == "['Metallica']"]
    if not metallica_tracks.empty:
        print("\n" + "=" * 60)
        print("SAMPLE RECORDS (3 METALLICA TRACKS - TRANSPOSED)")
        print(metallica_tracks.head(3).T)

    print("\n" + "=" * 60)
    print("NUMERIC FEATURES SUMMARY")
    numeric_cols = df.select_dtypes(include=["number"]).columns
    stats = df[numeric_cols].describe(percentiles=[0.25, 0.5, 0.75]).T
    print(stats[["count", "mean", "std", "min", "50%", "max"]].round(3).to_string())

    print("\n" + "=" * 60)
    print("TRACK NAME COLLISIONS")
    print(f"Total unique track names: {df['name'].nunique()}")
    
    

def clean(df: pd.DataFrame):
    '''
    Cleaning process consists of:   drop not needed columns
                                    dropping rows with any missing values
                                    cleaning string columns
                                    dropping duplicate IDs
    '''
    print(f"Data before cleaning: {len(df)} rows, {len(df.columns)} columns")
   
    # Keep only needed columns 
    target_cols = [
        "id", "name", "artists", "release_date", "year", "popularity",
        "duration_ms", "acousticness", "danceability", "energy",
        "instrumentalness", "liveness", "loudness", "speechiness",
        "tempo", "valence", "explicit", "key", "mode"
    ]
    before_cols = list(df.columns)
    df = df[[c for c in target_cols if c in df.columns]].copy()

    dropped_cols = [c for c in before_cols if c not in df.columns]
    print(f"Columns dropped: {len(dropped_cols)} -> {dropped_cols}")
    
    # Drop rows with any missing values
    before = len(df)
    df = df.dropna(subset=["id", "name", "artists", "popularity"]).copy()
    print(f"Rows dropped due to missing values: {before - len(df)}")

    # Clean string columns
    before = len(df)
    df["id"] = df["id"].astype(str).str.strip()
    df["name"] = df["name"].astype(str).str.strip()
    df = df[(df["id"] != "") & (df["name"] != "")] 
    print(f"Rows dropped due to empty strings: {before - len(df)}")

    # Drop duplicate IDs
    before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")   
    print(f"Rows dropped due to duplicates: {before - len(df)}")

    df["artists"] = df["artists"].apply(parse_artists)
    df["popularity"] = pd.to_numeric(df["popularity"], errors="coerce").fillna(0).astype(int)
    print(f"Data after cleaning: {len(df)} rows, {len(df.columns)} columns")
    return df


def parse_artists(val):
    '''
    Parse the artists column, which contains string representations of lists.
    Turns "['Santana', 'Rob Thomas']" into "Santana, Rob Thomas"
    '''
    try:
        parsed = ast.literal_eval(str(val))
        if isinstance(parsed, list):
            return ", ".join(str(a).strip() for a in parsed)
    except (ValueError, SyntaxError):
            pass
    return str(val).strip()

if __name__=="__main__":
    '''
    .csv contains aprox. 600k songs. Stats is called before and after cleaning to see the changes.
    '''
    filename = 'tracks.csv'
    filename_save = 'tracks_cleaned.csv'
    df = pd.read_csv(filename)
    # state='UNCLEAN'
    # stats(df,state)
    df = clean(df)
    state='CLEAN'
    stats(df,state)
    
    # Save to csv
    df.to_csv(filename_save, index=False)
    print(f"Cleaned data saved to {filename_save}")