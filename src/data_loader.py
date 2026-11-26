"""Load processed files. Cleaning remains in the notebooks."""
from io import BytesIO
from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "Data" / "Processed"

@st.cache_data(show_spinner=False)
def read_processed_csv(path, modified_time):
    # The file timestamp refreshes the cache when the processed CSV changes.
    return pd.read_csv(path)

def load_csv(filename):
    path = DATA / filename
    return read_processed_csv(str(path), path.stat().st_mtime_ns)

@st.cache_data(show_spinner=False)
def read_uploaded_csv(contents):
    return pd.read_csv(BytesIO(contents))
