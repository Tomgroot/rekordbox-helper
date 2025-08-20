import os
import shutil
import pandas as pd
import streamlit as st
import re

st.title("Music File Checker")

# Upload txt
txt_file = st.file_uploader("Upload playlist txt", type=["txt"])

# Select a file inside your music folder
folder = st.text_input("Enter the path to your music folder")

def normalize_text(text):
    # assumes text is already lowercase
    text = re.sub(r'\[.*?\]|\(.*?\)', '', text)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def is_match(filename_lower, title_lower, artists_lower):
    """
    Checks if a track (title and artists) matches a filename with more robust NLP rules.
    - Normalizes text by removing parenthesized content and special characters.
    - Title must be a substring of the filename.
    - All individual artists must be substrings of the filename.
    """
    filename_norm = normalize_text(filename_lower)
    title_norm = normalize_text(title_lower)

    if title_norm not in filename_norm:
        return False

    # Split artists by common separators like ',', '&', 'feat', 'ft'
    individual_artists = re.split(r'\s*,\s*|\s+feat\.?\s+|\s+ft\.?\s+|\s+&\s+', artists_lower)
    
    # Clean up artist list and remove any empty strings
    individual_artists = [artist.strip() for artist in individual_artists if artist.strip()]

    # Check if all normalized artists are present in the filename
    return all(normalize_text(artist) in filename_norm for artist in individual_artists)

if st.button("Process") and txt_file and folder:
    # Read txt into dataframe
    df = pd.read_csv(txt_file, sep="	", encoding="utf-16", engine="python")
    df.dropna(subset=["Track Title", "Artist"], inplace=True)
    track_titles = df["Track Title"].str.lower().tolist()
    artists = df["Artist"].str.lower().tolist()

    not_there_dir = os.path.join(folder, "not_there")
    os.makedirs(not_there_dir, exist_ok=True)
    st.write(folder)


    for file in os.listdir(folder):
        file_path = os.path.join(folder, file)
        if os.path.isfile(file_path):
            if file.lower().endswith(('.txt', '.jpg', '.jpeg', '.ds_store')):
                continue
            name = os.path.splitext(file)[0].lower()
            found = any(is_match(name, t, a) for t, a in zip(track_titles, artists))
            if not found:
                st.write("FOUND NEW: " + file)
                shutil.move(file_path, os.path.join(not_there_dir, file))

    st.success("Processing complete. Files moved to 'not_there' folder.")
