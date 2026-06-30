"""
Enhanced Xeno-canto Audio Extractor for Indian Bird Species
Downloads bird call audio files using scientific names and alternative terms
"""

import os
import requests
import json
import time
from pathlib import Path
from urllib.parse import quote

# Configuration
BASE_DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
OUTPUT_MODEL_DIR = r"D:\vinuu\Biids\bird_identifier_pro\assets\models"
RECORDINGS_PER_SPECIES = 15  # Increased for better dataset
AUDIO_QUALITY = "A"  # A = best quality
COUNTRY = "India"  # Focus on Indian recordings

# Xeno-canto API
XENOCANTO_API = "https://xeno-canto.org/api/2/recordings"

print("=" * 70)
print("🎵 Enhanced Xeno-canto Audio Extractor for Indian Birds")
print("=" * 70)

# Comprehensive bird species mapping with scientific names and alternatives
BIRD_SPECIES_MAPPING = {
    "Asian-Green-Bee-Eater": {
        "scientific": "Merops orientalis",
        "common_names": ["Asian Green Bee-eater", "Little Green Bee-eater", "Green Bee-eater"],
        "search_terms": ["Merops orientalis", "Asian Green Bee-eater", "Green Bee-eater India"]
    },
    "Brown-Headed-Barbet": {
        "scientific": "Psilopogon zeylanicus",
        "common_names": ["Brown-headed Barbet", "Large Green Barbet"],
        "search_terms": ["Psilopogon zeylanicus", "Megalaima zeylanica", "Brown-headed Barbet"]
    },
    "Cattle-Egret": {
        "scientific": "Bubulcus ibis",
        "common_names": ["Cattle Egret", "Western Cattle Egret"],
        "search_terms": ["Bubulcus ibis", "Cattle Egret", "Bubulcus coromandus"]
    },
    "Common-Kingfisher": {
        "scientific": "Alcedo atthis",
        "common_names": ["Common Kingfisher", "Eurasian Kingfisher", "River Kingfisher"],
        "search_terms": ["Alcedo atthis", "Common Kingfisher", "Eurasian Kingfisher"]
    },
    "Common-Myna": {
        "scientific": "Acridotheres tristis",
        "common_names": ["Common Myna", "Indian Myna", "Common Mynah"],
        "search_terms": ["Acridotheres tristis", "Common Myna", "Indian Myna"]
    },
    "Common-Rosefinch": {
        "scientific": "Carpodacus erythrinus",
        "common_names": ["Common Rosefinch", "Scarlet Rosefinch"],
        "search_terms": ["Carpodacus erythrinus", "Erythrina erythrina", "Common Rosefinch"]
    },
    "Common-Tailorbird": {
        "scientific": "Orthotomus sutorius",
        "common_names": ["Common Tailorbird", "Long-tailed Tailorbird"],
        "search_terms": ["Orthotomus sutorius", "Common Tailorbird", "Tailorbird India"]
    },
    "Coppersmith-Barbet": {
        "scientific": "Psilopogon haemacephalus",
        "common_names": ["Coppersmith Barbet", "Crimson-breasted Barbet"],
        "search_terms": ["Psilopogon haemacephalus", "Megalaima haemacephala", "Coppersmith Barbet"]
    },
    "Forest-Wagtail": {
        "scientific": "Dendronanthus indicus",
        "common_names": ["Forest Wagtail"],
        "search_terms": ["Dendronanthus indicus", "Forest Wagtail", "Motacilla indica"]
    },
    "Gray-Wagtail": {
        "scientific": "Motacilla cinerea",
        "common_names": ["Grey Wagtail", "Gray Wagtail"],
        "search_terms": ["Motacilla cinerea", "Grey Wagtail", "Gray Wagtail"]
    },
    "Hoopoe": {
        "scientific": "Upupa epops",
        "common_names": ["Eurasian Hoopoe", "Common Hoopoe"],
        "search_terms": ["Upupa epops", "Hoopoe", "Eurasian Hoopoe India"]
    },
    "House-Crow": {
        "scientific": "Corvus splendens",
        "common_names": ["House Crow", "Indian House Crow"],
        "search_terms": ["Corvus splendens", "House Crow", "Indian House Crow"]
    },
    "Indian-Grey-Hornbill": {
        "scientific": "Ocyceros birostris",
        "common_names": ["Indian Grey Hornbill", "Common Grey Hornbill"],
        "search_terms": ["Ocyceros birostris", "Indian Grey Hornbill", "Grey Hornbill"]
    },
    "Indian-Peacock": {
        "scientific": "Pavo cristatus",
        "common_names": ["Indian Peafowl", "Blue Peafowl", "Peacock"],
        "search_terms": ["Pavo cristatus", "Indian Peafowl", "Peacock"]
    },
    "Indian-Pitta": {
        "scientific": "Pitta brachyura",
        "common_names": ["Indian Pitta", "Blue-winged Pitta"],
        "search_terms": ["Pitta brachyura", "Indian Pitta"]
    },
    "Indian-Roller": {
        "scientific": "Coracias benghalensis",
        "common_names": ["Indian Roller", "Blue Jay"],
        "search_terms": ["Coracias benghalensis", "Indian Roller"]
    },
    "Jungle-Babbler": {
        "scientific": "Argya striata",
        "common_names": ["Jungle Babbler", "Seven Sisters"],
        "search_terms": ["Argya striata", "Turdoides striata", "Jungle Babbler"]
    },
    "Northern-Lapwing": {
        "scientific": "Vanellus vanellus",
        "common_names": ["Northern Lapwing", "Peewit", "Green Plover"],
        "search_terms": ["Vanellus vanellus", "Northern Lapwing"]
    },
    "Pigeon": {
        "scientific": "Columba livia",
        "common_names": ["Rock Dove", "Rock Pigeon", "Common Pigeon"],
        "search_terms": ["Columba livia", "Rock Pigeon", "Rock Dove India"]
    },
    "Red-Wattled-Lapwing": {
        "scientific": "Vanellus indicus",
        "common_names": ["Red-wattled Lapwing", "Did-he-do-it"],
        "search_terms": ["Vanellus indicus", "Red-wattled Lapwing"]
    },
    "Ruddy-Shelduck": {
        "scientific": "Tadorna ferruginea",
        "common_names": ["Ruddy Shelduck", "Brahminy Duck"],
        "search_terms": ["Tadorna ferruginea", "Ruddy Shelduck", "Brahminy Duck"]
    },
    "Rufous-Treepie": {
        "scientific": "Dendrocitta vagabunda",
        "common_names": ["Rufous Treepie", "Indian Treepie"],
        "search_terms": ["Dendrocitta vagabunda", "Rufous Treepie", "Indian Treepie"]
    },
    "Sarus-Crane": {
        "scientific": "Antigone antigone",
        "common_names": ["Sarus Crane"],
        "search_terms": ["Antigone antigone", "Grus antigone", "Sarus Crane"]
    },
    "White-Breasted-Kingfisher": {
        "scientific": "Halcyon smyrnensis",
        "common_names": ["White-throated Kingfisher", "White-breasted Kingfisher"],
        "search_terms": ["Halcyon smyrnensis", "White-throated Kingfisher", "White-breasted Kingfisher"]
    },
    "White-Breasted-Waterhen": {
        "scientific": "Amaurornis phoenicurus",
        "common_names": ["White-breasted Waterhen"],
        "search_terms": ["Amaurornis phoenicurus", "White-breasted Waterhen"]
    },
    "White-Wagtail": {
        "scientific": "Motacilla alba",
        "common_names": ["White Wagtail", "Pied Wagtail"],
        "search_terms": ["Motacilla alba", "White Wagtail", "Pied Wagtail"]
    }
}

def search_recordings(search_term, country=None, quality="A"):
    """Search for bird recordings on xeno-canto"""
    # Build query
    query = search_term
    if country:
        query += f" cnt:{country}"
    if quality:
        query += f" q:{quality}"
    
    url = f"{XENOCANTO_API}?query={quote(query)}"
    
    try:
        print(f"      🔍 Query: {query}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        recordings = data.get('recordings', [])
        print(f"      ✅ Found {len(recordings)} recordings")
        return recordings
    except Exception as e:
        print(f"      ⚠️  Search error: {e}")
        return []

def download_audio(recording, output_path):
    """Download a single audio file"""
    try:
        audio_url = f"https:{recording['file']}"
        
        response = requests.get(audio_url, timeout=60, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return True
    except Exception as e:
        print(f"      ❌ Download error: {e}")
        return False

def create_audio_metadata(recording):
    """Create metadata for downloaded audio"""
    return {
        "id": recording.get('id', ''),
        "species": recording.get('en', ''),
        "scientific_name": recording.get('gen', '') + ' ' + recording.get('sp', ''),
        "country": recording.get('cnt', ''),
        "location": recording.get('loc', ''),
        "recordist": recording.get('rec', ''),
        "date": recording.get('date', ''),
        "quality": recording.get('q', ''),
        "length": recording.get('length', ''),
        "url": recording.get('url', ''),
        "license": recording.get('lic', '')
    }

def search_with_fallback(species_info, country):
    """Try multiple search strategies with fallback"""
    all_recordings = []
    
    # Strategy 1: Scientific name with country
    print(f"   📚 Strategy 1: Scientific name + {country}")
    recordings = search_recordings(species_info['scientific'], country, AUDIO_QUALITY)
    if recordings:
        all_recordings.extend(recordings)
        if len(all_recordings) >= RECORDINGS_PER_SPECIES:
            return all_recordings[:RECORDINGS_PER_SPECIES]
    
    # Strategy 2: Alternative search terms with country
    print(f"   📚 Strategy 2: Alternative terms + {country}")
    for term in species_info['search_terms']:
        if len(all_recordings) >= RECORDINGS_PER_SPECIES:
            break
        recordings = search_recordings(term, country, AUDIO_QUALITY)
        if recordings:
            all_recordings.extend(recordings)
    
    if len(all_recordings) >= RECORDINGS_PER_SPECIES:
        return all_recordings[:RECORDINGS_PER_SPECIES]
    
    # Strategy 3: Scientific name without country filter
    print(f"   📚 Strategy 3: Scientific name (global)")
    recordings = search_recordings(species_info['scientific'], None, AUDIO_QUALITY)
    if recordings:
        all_recordings.extend(recordings)
    
    # Strategy 4: Try with lower quality if still not enough
    if len(all_recordings) < RECORDINGS_PER_SPECIES:
        print(f"   📚 Strategy 4: Lower quality (B grade)")
        recordings = search_recordings(species_info['scientific'], country, "B")
        if recordings:
            all_recordings.extend(recordings)
    
    return all_recordings[:RECORDINGS_PER_SPECIES]

def main():
    print("\n📋 Step 1: Indian Bird Species Information")
    print(f"   Total species: {len(BIRD_SPECIES_MAPPING)}")
    print(f"   Target recordings per species: {RECORDINGS_PER_SPECIES}")
    
    # Display species info
    print("\n🐦 Species List:")
    for i, (folder_name, info) in enumerate(BIRD_SPECIES_MAPPING.items(), 1):
        print(f"   {i:2d}. {folder_name:35s} → {info['scientific']}")
    
    # Statistics
    total_species = len(BIRD_SPECIES_MAPPING)
    successful_downloads = 0
    failed_species = []
    total_downloaded = 0
    
    # Process each species
    print(f"\n🎵 Step 2: Downloading Audio Files")
    print("=" * 70)
    
    for idx, (folder_name, species_info) in enumerate(BIRD_SPECIES_MAPPING.items(), 1):
        print(f"\n[{idx}/{total_species}] {folder_name}")
        print(f"   Scientific: {species_info['scientific']}")
        
        # Create sounds directory
        sounds_dir = os.path.join(BASE_DATA_DIR, folder_name, "sounds")
        os.makedirs(sounds_dir, exist_ok=True)
        
        # Search with fallback strategies
        all_recordings = search_with_fallback(species_info, COUNTRY)
        
        if not all_recordings:
            print(f"   ❌ No recordings available after trying all strategies")
            failed_species.append(folder_name)
            continue
        
        print(f"   ✅ Total found: {len(all_recordings)} recordings")
        
        # Download recordings
        downloaded = 0
        metadata_list = []
        
        for i, recording in enumerate(all_recordings):
            recording_id = recording.get('id', f'unknown_{i}')
            file_type = recording.get('file', '').split('.')[-1] or 'mp3'
            filename = f"XC{recording_id}.{file_type}"
            output_path = os.path.join(sounds_dir, filename)
            
            # Skip if already exists
            if os.path.exists(output_path):
                print(f"      ⏭️  [{i+1:2d}/{len(all_recordings):2d}] {filename} (exists)")
                downloaded += 1
                continue
            
            print(f"      ⬇️  [{i+1:2d}/{len(all_recordings):2d}] {filename}...", end=' ')
            
            if download_audio(recording, output_path):
                print("✅")
                downloaded += 1
                total_downloaded += 1
                metadata_list.append(create_audio_metadata(recording))
                time.sleep(1)  # Be nice to xeno-canto servers
            else:
                print("❌")
        
        # Save metadata
        if metadata_list:
            metadata_path = os.path.join(sounds_dir, "metadata.json")
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "species": folder_name,
                    "scientific_name": species_info['scientific'],
                    "common_names": species_info['common_names'],
                    "download_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "total_recordings": downloaded,
                    "recordings": metadata_list
                }, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Downloaded {downloaded} audio files")
        print(f"   📁 Saved to: {sounds_dir}")
        
        if downloaded > 0:
            successful_downloads += 1
    
    # Create audio labels file for model training
    print("\n💾 Step 3: Creating Audio Labels File")
    audio_labels = {
        "labels": list(BIRD_SPECIES_MAPPING.keys()),
        "num_classes": len(BIRD_SPECIES_MAPPING),
        "scientific_names": {k: v['scientific'] for k, v in BIRD_SPECIES_MAPPING.items()},
        "note": "26 Indian bird species with scientific names"
    }
    
    labels_path = os.path.join(OUTPUT_MODEL_DIR, "indian_bird_audio_labels.json")
    os.makedirs(OUTPUT_MODEL_DIR, exist_ok=True)
    
    with open(labels_path, 'w', encoding='utf-8') as f:
        json.dump(audio_labels, f, indent=2, ensure_ascii=False)
    
    print(f"   ✅ Labels saved: {labels_path}")
    
    # Final summary
    print("\n" + "=" * 70)
    print("✅ AUDIO EXTRACTION COMPLETE!")
    print("=" * 70)
    print(f"\n📊 Summary:")
    print(f"   Total species: {total_species}")
    print(f"   Successfully downloaded: {successful_downloads} species")
    print(f"   Total audio files: {total_downloaded}")
    print(f"   Failed: {len(failed_species)} species")
    
    if failed_species:
        print(f"\n⚠️  Species with no recordings:")
        for species in failed_species:
            print(f"   - {species}")
            if species in BIRD_SPECIES_MAPPING:
                print(f"     Scientific: {BIRD_SPECIES_MAPPING[species]['scientific']}")
    
    print(f"\n📁 Audio files organized in:")
    print(f"   {BASE_DATA_DIR}\\[bird_name]\\sounds\\")
    print(f"\n🎯 Average recordings per species: {total_downloaded / max(successful_downloads, 1):.1f}")
    print("\n✨ Ready to train audio model!")
    print(f"   Run: python train_audio_model.py")

if __name__ == "__main__":
    main()