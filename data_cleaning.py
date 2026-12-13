import pandas as pd

def stats(df: pd.DataFrame, state: str):
    '''
    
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
    Cleaning process consists of:   dropping rows with any missing values
                                    
    '''
    print(f"Data before cleaning: {len(df)} rows, {len(df.columns)} columns")
    
    df = df.dropna(subset=["id", "name", "artists", "popularity"]).copy()

    df["id"] = df["id"].astype(str).str.strip()
    df["name"] = df["name"].astype(str).str.strip()
    df = df[(df["id"] != "") & (df["name"] != "")]    
    
    print(f"Data after cleaning: {len(df)} rows, {len(df.columns)} columns")
    return df

if __name__=="__main__":
    '''
    Filename contains aprox. 600k songs. Stats is called before and after cleaning.
    '''
    filename = 'tracks.csv'
    df = pd.read_csv(filename)
    state='UNCLEAN'
    stats(df,state)
    df = clean(df)
    # state='CLEAN'
    # stats(df,state)