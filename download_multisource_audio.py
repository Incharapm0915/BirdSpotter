"""
Multi-Source Bird Audio Downloader
Downloads from multiple sources: Xeno-canto, Macaulay Library, iNaturalist, FreeSound
"""

import os
import requests
import json
import time
from pathlib import Path
from urllib.parse import quote, urlencode
import re

# Configuration
BASE_DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
OUTPUT_MODEL_DIR = r"D:\vinuu\Biids\bird_identifier_pro\assets\models"
RECORDINGS_PER_SPECIES = 15
MIN_RECORDINGS = 10  # Minimum acceptable

print("=" * 80)
print("🌍 Multi-Source Bird Audio Downloader")
print("=" * 80)

# Bird species mapping (same as before)
BIRD_SPECIES_MAPPING = {
    "Asian-Green-Bee-Eater": {
        "scientific": "Merops orientalis",
        "common_names": ["Asian Green Bee-eater", "Little Green Bee-eater"],
    },
    "Brown-Headed-Barbet": {
        "scientific": "Psilopogon zeylanicus",
        "common_names": ["Brown-headed Barbet"],
    },
    "Cattle-Egret": {
        "scientific": "Bubulcus ibis",
        "common_names": ["Cattle Egret"],
    },
    "Common-Kingfisher": {
        "scientific": "Alcedo atthis",
        "common_names": ["Common Kingfisher", "Eurasian Kingfisher"],
    },
    "Common-Myna": {
        "scientific": "Acridotheres tristis",
        "common_names": ["Common Myna", "Indian Myna"],
    },
    "Common-Rosefinch": {
        "scientific": "Carpodacus erythrinus",
        "common_names": ["Common Rosefinch"],
    },
    "Common-Tailorbird": {
        "scientific": "Orthotomus sutorius",
        "common_names": ["Common Tailorbird"],
    },
    "Coppersmith-Barbet": {
        "scientific": "Psilopogon haemacephalus",
        "common_names": ["Coppersmith Barbet"],
    },
    "Forest-Wagtail": {
        "scientific": "Dendronanthus indicus",
        "common_names": ["Forest Wagtail"],
    },
    "Gray-Wagtail": {
        "scientific": "Motacilla cinerea",
        "common_names": ["Grey Wagtail", "Gray Wagtail"],
    },
    "Hoopoe": {
        "scientific": "Upupa epops",
        "common_names": ["Eurasian Hoopoe", "Common Hoopoe"],
    },
    "House-Crow": {
        "scientific": "Corvus splendens",
        "common_names": ["House Crow", "Indian House Crow"],
    },
    "Indian-Grey-Hornbill": {
        "scientific": "Ocyceros birostris",
        "common_names": ["Indian Grey Hornbill"],
    },
    "Indian-Peacock": {
        "scientific": "Pavo cristatus",
        "common_names": ["Indian Peafowl", "Blue Peafowl", "Peacock"],
    },
    "Indian-Pitta": {
        "scientific": "Pitta brachyura",
        "common_names": ["Indian Pitta"],
    },
    "Indian-Roller": {
        "scientific": "Coracias benghalensis",
        "common_names": ["Indian Roller"],
    },
    "Jungle-Babbler": {
        "scientific": "Argya striata",
        "common_names": ["Jungle Babbler", "Seven Sisters"],
    },
    "Northern-Lapwing": {
        "scientific": "Vanellus vanellus",
        "common_names": ["Northern Lapwing"],
    },
    "Pigeon": {
        "scientific": "Columba livia",
        "common_names": ["Rock Dove", "Rock Pigeon"],
    },
    "Red-Wattled-Lapwing": {
        "scientific": "Vanellus indicus",
        "common_names": ["Red-wattled Lapwing"],
    },
    "Ruddy-Shelduck": {
        "scientific": "Tadorna ferruginea",
        "common_names": ["Ruddy Shelduck", "Brahminy Duck"],
    },
    "Rufous-Treepie": {
        "scientific": "Dendrocitta vagabunda",
        "common_names": ["Rufous Treepie", "Indian Treepie"],
    },
    "Sarus-Crane": {
        "scientific": "Antigone antigone",
        "common_names": ["Sarus Crane"],
    },
    "White-Breasted-Kingfisher": {
        "scientific": "Halcyon smyrnensis",
        "common_names": ["White-throated Kingfisher", "White-breasted Kingfisher"],
    },
    "White-Breasted-Waterhen": {
        "scientific": "Amaurornis phoenicurus",
        "common_names": ["White-breasted Waterhen"],
    },
    "White-Wagtail": {
        "scientific": "Motacilla alba",
        "common_names": ["White Wagtail", "Pied Wagtail"],
    }
}

# =============================================================================
# SOURCE 1: XENO-CANTO
# =============================================================================
class XenoCantoDownloader:
    API_URL = "https://xeno-canto.org/api/2/recordings"
    
    @staticmethod
    def search(scientific_name, country="India", quality="A"):
        """Search Xeno-canto"""
        query = f"{scientific_name}"
        if country:
            query += f" cnt:{country}"
        if quality:
            query += f" q:{quality}"
        
        url = f"{XenoCantoDownloader.API_URL}?query={quote(query)}"
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()
            recordings = data.get('recordings', [])
            
            results = []
            for rec in recordings:
                results.append({
                    'source': 'xeno-canto',
                    'id': rec.get('id', ''),
                    'url': f"https:{rec.get('file', '')}",
                    'filename': f"XC{rec.get('id', 'unknown')}.mp3",
                    'quality': rec.get('q', ''),
                    'recordist': rec.get('rec', ''),
                    'location': rec.get('loc', ''),
                    'country': rec.get('cnt', ''),
                    'license': rec.get('lic', ''),
                })
            
            return results
        except Exception as e:
            print(f"         Xeno-canto error: {e}")
            return []

# =============================================================================
# SOURCE 2: MACAULAY LIBRARY (Cornell Lab)
# =============================================================================
class MacaulayLibraryDownloader:
    API_URL = "https://search.macaulaylibrary.org/catalog.json"
    
    @staticmethod
    def search(scientific_name, country="IN", limit=20):
        """Search Macaulay Library"""
        params = {
            'searchField': 'species',
            'q': scientific_name,
            'mediaType': 'a',  # audio only
            'sort': 'rating_rank_desc',
            'count': limit,
        }
        
        if country:
            params['regionCode'] = country
        
        try:
            response = requests.get(MacaulayLibraryDownloader.API_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get('results', {}).get('content', []):
                # Macaulay Library doesn't provide direct audio URLs in API
                # We need to construct URLs
                asset_id = item.get('assetId', '')
                if asset_id:
                    # Construct audio preview URL
                    audio_url = f"https://cdn.download.ams.birds.cornell.edu/api/v1/asset/{asset_id}/mp3"
                    
                    results.append({
                        'source': 'macaulay',
                        'id': asset_id,
                        'url': audio_url,
                        'filename': f"ML{asset_id}.mp3",
                        'quality': item.get('rating', ''),
                        'recordist': item.get('userDisplayName', ''),
                        'location': item.get('locationId', ''),
                        'country': item.get('countryCode', ''),
                        'license': 'Macaulay Library',
                    })
            
            return results
        except Exception as e:
            print(f"         Macaulay Library error: {e}")
            return []

# =============================================================================
# SOURCE 3: INATURALIST
# =============================================================================
class iNaturalistDownloader:
    API_URL = "https://api.inaturalist.org/v1"
    
    @staticmethod
    def search(scientific_name, place_id=6681, limit=20):  # place_id=6681 is India
        """Search iNaturalist"""
        # First, get taxon ID
        try:
            taxon_url = f"{iNaturalistDownloader.API_URL}/taxa"
            taxon_params = {'q': scientific_name, 'rank': 'species'}
            taxon_resp = requests.get(taxon_url, params=taxon_params, timeout=30)
            taxon_resp.raise_for_status()
            taxon_data = taxon_resp.json()
            
            if not taxon_data.get('results'):
                return []
            
            taxon_id = taxon_data['results'][0]['id']
            
            # Get observations with sounds
            obs_url = f"{iNaturalistDownloader.API_URL}/observations"
            obs_params = {
                'taxon_id': taxon_id,
                'place_id': place_id,
                'sounds': 'true',
                'per_page': limit,
                'order': 'desc',
                'order_by': 'created_at'
            }
            
            obs_resp = requests.get(obs_url, params=obs_params, timeout=30)
            obs_resp.raise_for_status()
            obs_data = obs_resp.json()
            
            results = []
            for obs in obs_data.get('results', []):
                for sound in obs.get('sounds', []):
                    if sound.get('file_url'):
                        results.append({
                            'source': 'inaturalist',
                            'id': sound.get('id', ''),
                            'url': sound.get('file_url', ''),
                            'filename': f"iNat{sound.get('id', 'unknown')}.mp3",
                            'quality': 'unknown',
                            'recordist': obs.get('user', {}).get('login', ''),
                            'location': obs.get('place_guess', ''),
                            'country': 'India',
                            'license': sound.get('license_code', 'CC-BY-NC'),
                        })
            
            return results
        except Exception as e:
            print(f"         iNaturalist error: {e}")
            return []

# =============================================================================
# SOURCE 4: FREESOUND (Generic bird calls - last resort)
# =============================================================================
class FreeSoundDownloader:
    API_URL = "https://freesound.org/apiv2"
    # NOTE: Requires API key - user needs to register at freesound.org
    API_KEY = None  # Set this if you have a FreeSound API key
    
    @staticmethod
    def search(common_name, limit=10):
        """Search FreeSound"""
        if not FreeSoundDownloader.API_KEY:
            return []
        
        try:
            params = {
                'query': f"{common_name} bird call",
                'filter': 'tag:bird',
                'token': FreeSoundDownloader.API_KEY,
                'page_size': limit
            }
            
            response = requests.get(f"{FreeSoundDownloader.API_URL}/search/text/", 
                                   params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for sound in data.get('results', []):
                results.append({
                    'source': 'freesound',
                    'id': sound.get('id', ''),
                    'url': sound.get('previews', {}).get('preview-hq-mp3', ''),
                    'filename': f"FS{sound.get('id', 'unknown')}.mp3",
                    'quality': 'preview',
                    'recordist': sound.get('username', ''),
                    'location': '',
                    'country': '',
                    'license': sound.get('license', ''),
                })
            
            return results
        except Exception as e:
            print(f"         FreeSound error: {e}")
            return []

# =============================================================================
# DOWNLOAD MANAGER
# =============================================================================
def download_audio(recording, output_path):
    """Download audio file from URL"""
    try:
        response = requests.get(recording['url'], timeout=60, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return True
    except Exception as e:
        print(f" ❌ [{e}]")
        return False

def search_all_sources(scientific_name, common_names):
    """Search all available sources"""
    all_recordings = []
    
    # Source 1: Xeno-canto (Primary)
    print("      📡 Xeno-canto...", end='')
    xc_recordings = XenoCantoDownloader.search(scientific_name, "India", "A")
    if not xc_recordings:
        xc_recordings = XenoCantoDownloader.search(scientific_name, None, "A")
    print(f" {len(xc_recordings)} found")
    all_recordings.extend(xc_recordings)
    
    # Source 2: Macaulay Library
    print("      📡 Macaulay Library...", end='')
    ml_recordings = MacaulayLibraryDownloader.search(scientific_name, "IN")
    print(f" {len(ml_recordings)} found")
    all_recordings.extend(ml_recordings)
    
    # Source 3: iNaturalist
    print("      📡 iNaturalist...", end='')
    inat_recordings = iNaturalistDownloader.search(scientific_name)
    print(f" {len(inat_recordings)} found")
    all_recordings.extend(inat_recordings)
    
    # Source 4: FreeSound (if API key available)
    if FreeSoundDownloader.API_KEY and common_names:
        print("      📡 FreeSound...", end='')
        fs_recordings = FreeSoundDownloader.search(common_names[0])
        print(f" {len(fs_recordings)} found")
        all_recordings.extend(fs_recordings)
    
    return all_recordings

# =============================================================================
# MAIN DOWNLOAD PROCESS
# =============================================================================
def main():
    print("\n📋 Multi-Source Download Configuration")
    print(f"   Sources: Xeno-canto, Macaulay Library, iNaturalist")
    print(f"   Target: {RECORDINGS_PER_SPECIES} recordings per species")
    print(f"   Minimum: {MIN_RECORDINGS} recordings per species")
    
    total_species = len(BIRD_SPECIES_MAPPING)
    successful_downloads = 0
    failed_species = []
    total_downloaded = 0
    
    print(f"\n🌍 Processing {total_species} Indian Bird Species")
    print("=" * 80)
    
    for idx, (folder_name, species_info) in enumerate(BIRD_SPECIES_MAPPING.items(), 1):
        print(f"\n[{idx}/{total_species}] {folder_name}")
        print(f"   Scientific: {species_info['scientific']}")
        
        # Create sounds directory
        sounds_dir = os.path.join(BASE_DATA_DIR, folder_name, "sounds")
        os.makedirs(sounds_dir, exist_ok=True)
        
        # Search all sources
        print(f"   🔍 Searching all sources...")
        all_recordings = search_all_sources(
            species_info['scientific'],
            species_info.get('common_names', [])
        )
        
        print(f"   ✅ Total found: {len(all_recordings)} recordings")
        
        if len(all_recordings) < MIN_RECORDINGS:
            print(f"   ⚠️  Only {len(all_recordings)} recordings (min {MIN_RECORDINGS})")
            if len(all_recordings) == 0:
                failed_species.append(folder_name)
                continue
        
        # Download recordings
        downloaded = 0
        metadata_list = []
        
        for i, recording in enumerate(all_recordings[:RECORDINGS_PER_SPECIES]):
            output_path = os.path.join(sounds_dir, recording['filename'])
            
            # Skip if exists
            if os.path.exists(output_path):
                print(f"      ⏭️  [{i+1:2d}] {recording['filename']} (exists)")
                downloaded += 1
                continue
            
            print(f"      ⬇️  [{i+1:2d}] {recording['filename']} [{recording['source']}]...", end='')
            
            if download_audio(recording, output_path):
                print(" ✅")
                downloaded += 1
                total_downloaded += 1
                metadata_list.append(recording)
                time.sleep(0.5)  # Be polite
            else:
                print(" ❌")
        
        # Save metadata
        if metadata_list:
            metadata_path = os.path.join(sounds_dir, "metadata.json")
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "species": folder_name,
                    "scientific_name": species_info['scientific'],
                    "common_names": species_info.get('common_names', []),
                    "download_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "total_recordings": downloaded,
                    "sources_used": list(set([r['source'] for r in metadata_list])),
                    "recordings": metadata_list
                }, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Downloaded {downloaded} audio files")
        
        if downloaded >= MIN_RECORDINGS:
            successful_downloads += 1
        else:
            failed_species.append(folder_name)
    
    # Final summary
    print("\n" + "=" * 80)
    print("✅ MULTI-SOURCE DOWNLOAD COMPLETE!")
    print("=" * 80)
    print(f"\n📊 Summary:")
    print(f"   Total species: {total_species}")
    print(f"   Successful: {successful_downloads} species (≥{MIN_RECORDINGS} recordings)")
    print(f"   Partial: {total_species - successful_downloads - len(failed_species)} species")
    print(f"   Failed: {len(failed_species)} species (0 recordings)")
    print(f"   Total audio files: {total_downloaded}")
    
    if failed_species:
        print(f"\n⚠️  Species with no recordings:")
        for species in failed_species:
            print(f"   - {species}")
    
    print(f"\n📁 Files saved in: {BASE_DATA_DIR}\\[bird_name]\\sounds\\")
    print("\n✨ Ready for audio model training!")

if __name__ == "__main__":
    main()