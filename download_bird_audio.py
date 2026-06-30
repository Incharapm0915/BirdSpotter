"""
Xeno-canto Bird Audio Downloader
Downloads bird sounds from xeno-canto.org for training
"""

import requests
import os
import json
import time
from pathlib import Path
from tqdm import tqdm

# Configuration
DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
MIN_AUDIO_PER_SPECIES = 10  # Minimum audio files to download per species
MAX_AUDIO_PER_SPECIES = 50  # Maximum audio files to download per species
QUALITY_FILTER = 'B'  # A = Excellent, B = Good, C = Fair (use 'A' or 'B' for best results)

print("="*60)
print("🎵 XENO-CANTO BIRD AUDIO DOWNLOADER")
print("="*60)
print()
print(f"📁 Dataset: {DATASET_PATH}")
print(f"🎯 Target: {MIN_AUDIO_PER_SPECIES}-{MAX_AUDIO_PER_SPECIES} audio files per species")
print(f"⭐ Quality filter: {QUALITY_FILTER} (Excellent)")
print()

def get_bird_list():
    """Get list of bird species from dataset"""
    bird_folders = []
    for folder in sorted(os.listdir(DATASET_PATH)):
        if os.path.isdir(os.path.join(DATASET_PATH, folder)):
            # Extract bird name (e.g., "001.Black_footed_Albatross" -> "Black-footed Albatross")
            if '.' in folder:
                name = folder.split('.', 1)[1]
            else:
                name = folder
            # Replace underscores with spaces
            name = name.replace('_', ' ')
            bird_folders.append({
                'folder': folder,
                'name': name,
                'search_name': name.replace('_', '-')
            })
    return bird_folders

def count_existing_audio(sounds_path):
    """Count existing audio files in sounds folder"""
    if not os.path.exists(sounds_path):
        return 0
    return len([f for f in os.listdir(sounds_path) 
               if f.lower().endswith(('.mp3', '.wav', '.ogg', '.flac'))])

def search_xeno_canto(bird_name, max_results=50):
    """Search xeno-canto for bird recordings"""
    url = "https://xeno-canto.org/api/2/recordings"
    
    # Build query
    query = f"{bird_name}"
    if QUALITY_FILTER:
        query += f" q:{QUALITY_FILTER}"
    
    params = {
        'query': query,
        'page': 1
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        recordings = data.get('recordings', [])
        total_results = int(data.get('numRecordings', 0))
        
        print(f"   Found {total_results} recordings for '{bird_name}'")
        
        return recordings[:max_results]
        
    except Exception as e:
        print(f"   ❌ Error searching for '{bird_name}': {e}")
        return []

def download_audio(recording, output_path):
    """Download a single audio file"""
    try:
        # Get download URL
        file_url = recording.get('file')
        if not file_url:
            return False
        
        # Add https if missing
        if file_url.startswith('//'):
            file_url = 'https:' + file_url
        
        # Get filename
        recording_id = recording.get('id', 'unknown')
        filename = f"XC{recording_id}.mp3"
        filepath = os.path.join(output_path, filename)
        
        # Skip if already exists
        if os.path.exists(filepath):
            return True
        
        # Download
        response = requests.get(file_url, timeout=30)
        response.raise_for_status()
        
        # Save file
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        return True
        
    except Exception as e:
        print(f"      ⚠️ Download failed: {e}")
        return False

def download_species_audio(bird_info):
    """Download audio for a single species"""
    folder = bird_info['folder']
    name = bird_info['name']
    search_name = bird_info['search_name']
    
    sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
    os.makedirs(sounds_path, exist_ok=True)
    
    # Count existing audio
    existing_count = count_existing_audio(sounds_path)
    
    print(f"\n📦 {folder}")
    print(f"   Current audio files: {existing_count}")
    
    # Check if we need more
    if existing_count >= MIN_AUDIO_PER_SPECIES:
        print(f"   ✅ Already has enough audio files (>= {MIN_AUDIO_PER_SPECIES})")
        return existing_count
    
    needed = MAX_AUDIO_PER_SPECIES - existing_count
    print(f"   🎯 Need to download: {needed} more files")
    
    # Search xeno-canto
    recordings = search_xeno_canto(search_name, max_results=needed)
    
    if not recordings:
        print(f"   ⚠️ No recordings found on xeno-canto")
        return existing_count
    
    # Download recordings
    downloaded = 0
    for recording in tqdm(recordings, desc=f"   Downloading", leave=False):
        if download_audio(recording, sounds_path):
            downloaded += 1
            time.sleep(0.5)  # Be nice to the server
        
        # Stop if we have enough
        new_count = count_existing_audio(sounds_path)
        if new_count >= MAX_AUDIO_PER_SPECIES:
            break
    
    final_count = count_existing_audio(sounds_path)
    print(f"   ✅ Downloaded {downloaded} files (Total: {final_count})")
    
    return final_count

def main():
    """Main function"""
    # Get bird list
    print("📋 Loading bird species list...")
    birds = get_bird_list()
    print(f"✅ Found {len(birds)} bird species\n")
    
    # Ask user
    print("Options:")
    print("1. Download for ALL species")
    print("2. Download for species with < 20 audio files")
    print("3. Download for species with 0 audio files")
    print()
    
    choice = input("Enter choice (1/2/3): ").strip()
    
    # Filter birds based on choice
    if choice == '2':
        birds_to_process = []
        for bird in birds:
            sounds_path = os.path.join(DATASET_PATH, bird['folder'], 'sounds')
            count = count_existing_audio(sounds_path)
            if count < 20:
                birds_to_process.append(bird)
        print(f"\n📊 Will process {len(birds_to_process)} species with < 20 audio files\n")
    elif choice == '3':
        birds_to_process = []
        for bird in birds:
            sounds_path = os.path.join(DATASET_PATH, bird['folder'], 'sounds')
            count = count_existing_audio(sounds_path)
            if count == 0:
                birds_to_process.append(bird)
        print(f"\n📊 Will process {len(birds_to_process)} species with 0 audio files\n")
    else:
        birds_to_process = birds
        print(f"\n📊 Will process ALL {len(birds_to_process)} species\n")
    
    if not birds_to_process:
        print("✅ All species already have enough audio!")
        return
    
    input("Press ENTER to start downloading...")
    print()
    
    # Download audio for each species
    total_downloaded = 0
    successful_species = 0
    
    for i, bird in enumerate(birds_to_process, 1):
        print(f"\n[{i}/{len(birds_to_process)}]", end=" ")
        final_count = download_species_audio(bird)
        
        if final_count >= MIN_AUDIO_PER_SPECIES:
            successful_species += 1
        
        # Be nice to the server - wait between species
        if i < len(birds_to_process):
            time.sleep(2)
    
    # Summary
    print("\n" + "="*60)
    print("🎉 DOWNLOAD COMPLETE!")
    print("="*60)
    print(f"✅ Processed: {len(birds_to_process)} species")
    print(f"✅ Species with >= {MIN_AUDIO_PER_SPECIES} audio: {successful_species}")
    print()
    print("📊 Next steps:")
    print("   1. Run: python train_audio_classifier.py")
    print("   2. Wait for training to complete (~2-3 hours)")
    print("   3. Test your app!")
    print()

if __name__ == "__main__":
    main()