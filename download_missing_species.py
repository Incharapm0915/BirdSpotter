"""
Targeted Download for Missing Species
Uses alternative scientific names, broader searches, and relaxed quality filters

🎓 ACADEMIC USE - NON-COMMERCIAL
This script downloads bird audio from Xeno-canto.org for academic research.
All recordings are Creative Commons licensed and require attribution to recordists.

Creative Commons Licenses Accepted:
- CC0 (Public Domain)
- CC-BY (Attribution required)
- CC-BY-SA (Attribution + ShareAlike)
- CC-BY-NC (Attribution + Non-Commercial) ✅ Perfect for academic use
- CC-BY-NC-SA (Attribution + Non-Commercial + ShareAlike)
- CC-BY-NC-ND (Attribution + Non-Commercial + No Derivatives)

📚 Usage Compliance:
✅ Academic research
✅ Educational projects
✅ Non-commercial ML training
✅ Student theses/dissertations
❌ Commercial products
❌ Selling trained models
❌ Revenue-generating apps

⚠️ Attribution Required:
When publishing research, cite: "Audio recordings from Xeno-canto.org contributors"
Include recordist names from metadata.json in acknowledgments
"""

import os
import requests
import json
import time
from urllib.parse import quote

BASE_DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
RECORDINGS_PER_SPECIES = 12

print("=" * 80)
print("🎯 Targeted Download for Missing Species")
print("=" * 80)

# ENHANCED mapping with alternative scientific names and strategies
MISSING_SPECIES = {
    "Cattle-Egret": {
        "scientific": ["Bubulcus ibis", "Bubulcus coromandus", "Ardea ibis"],
        "common": ["Cattle Egret", "Western Cattle Egret", "Eastern Cattle Egret"],
        "genus_only": "Bubulcus",  # Last resort: search genus
        "family": "Ardeidae",  # Herons and Egrets
        "notes": "Try Eastern Cattle Egret (coromandus) - more common in Asia"
    },
    "Common-Kingfisher": {
        "scientific": ["Alcedo atthis", "Alcedo atthis bengalensis"],
        "common": ["Common Kingfisher", "Eurasian Kingfisher", "River Kingfisher", "Small Blue Kingfisher"],
        "genus_only": "Alcedo",
        "family": "Alcedinidae",
        "notes": "Very common - should have many recordings"
    },
    "Common-Rosefinch": {
        "scientific": ["Carpodacus erythrinus", "Erythrina erythrina"],
        "common": ["Common Rosefinch", "Scarlet Rosefinch", "Rosefinch"],
        "genus_only": "Carpodacus",
        "family": "Fringillidae",
        "notes": "Migratory - try broader geographic search"
    },
    "Forest-Wagtail": {
        "scientific": ["Dendronanthus indicus", "Motacilla indica"],
        "common": ["Forest Wagtail", "Indian Forest Wagtail"],
        "genus_only": "Dendronanthus",
        "family": "Motacillidae",
        "notes": "Less common - may need global search"
    },
    "Gray-Wagtail": {
        "scientific": ["Motacilla cinerea"],
        "common": ["Grey Wagtail", "Gray Wagtail", "Gray-backed Wagtail"],
        "genus_only": "Motacilla",
        "family": "Motacillidae",
        "notes": "Common - should be available globally"
    },
    "Northern-Lapwing": {
        "scientific": ["Vanellus vanellus"],
        "common": ["Northern Lapwing", "Peewit", "Lapwing", "Green Plover"],
        "genus_only": "Vanellus",
        "family": "Charadriidae",
        "notes": "European species - try global search"
    },
    "Ruddy-Shelduck": {
        "scientific": ["Tadorna ferruginea", "Casarca ferruginea"],
        "common": ["Ruddy Shelduck", "Brahminy Duck", "Ruddy Duck"],
        "genus_only": "Tadorna",
        "family": "Anatidae",
        "notes": "Distinctive call - should be findable"
    },
    "Sarus-Crane": {
        "scientific": ["Antigone antigone", "Grus antigone"],
        "common": ["Sarus Crane", "Indian Sarus Crane"],
        "genus_only": "Antigone",
        "family": "Gruidae",
        "notes": "Endangered - may have limited recordings"
    },
    "White-Wagtail": {
        "scientific": ["Motacilla alba"],
        "common": ["White Wagtail", "Pied Wagtail", "Water Wagtail"],
        "genus_only": "Motacilla",
        "family": "Motacillidae",
        "notes": "Very common globally - should be easy"
    }
}

def search_xeno_canto(query, quality=None):
    """Search Xeno-canto with query - accepts all CC licenses for academic use"""
    url = f"https://xeno-canto.org/api/2/recordings?query={quote(query)}"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        recordings = data.get('recordings', [])
        
        results = []
        for rec in recordings:
            # Filter by quality if specified
            if quality and rec.get('q', '') not in quality:
                continue
            
            # Get license info - accept ALL Creative Commons licenses for academic use
            lic = rec.get('lic', '')
            
            results.append({
                'source': 'xeno-canto',
                'id': rec.get('id', ''),
                'url': f"https:{rec.get('file', '')}",
                'filename': f"XC{rec.get('id', 'unknown')}.mp3",
                'quality': rec.get('q', ''),
                'recordist': rec.get('rec', ''),
                'location': rec.get('loc', ''),
                'country': rec.get('cnt', ''),
                'license': lic,  # Store license info for attribution
                'remarks': rec.get('rmk', ''),
            })
        
        return results
    except Exception as e:
        print(f" Error: {e}")
        return []

def download_audio(recording, output_path):
    """Download audio file"""
    try:
        response = requests.get(recording['url'], timeout=60, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except:
        return False

def search_with_progressive_relaxation(species_info):
    """Progressive search strategy - relax constraints gradually"""
    all_results = []
    
    # Strategy 1: Primary scientific name + India + Grade A
    print(f"      📍 Strategy 1: Scientific name + India + Grade A")
    for sci_name in species_info['scientific'][:1]:  # Try first one
        query = f"{sci_name} cnt:India q:A"
        results = search_xeno_canto(query)
        print(f"         {sci_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 2: All scientific names + India (any quality)
    print(f"      📍 Strategy 2: All scientific names + India (any quality)")
    for sci_name in species_info['scientific']:
        query = f"{sci_name} cnt:India"
        results = search_xeno_canto(query)
        print(f"         {sci_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 3: Primary scientific name + Asia (Grade A or B)
    print(f"      📍 Strategy 3: Scientific name + Asia + Grade A/B")
    for sci_name in species_info['scientific'][:1]:
        query = f"{sci_name} area:Asia q:A,B"
        results = search_xeno_canto(query)
        print(f"         {sci_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 4: Common names + India
    print(f"      📍 Strategy 4: Common names + India")
    for common_name in species_info['common'][:2]:  # Try top 2
        query = f"{common_name} cnt:India"
        results = search_xeno_canto(query)
        print(f"         {common_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 5: Global search with primary scientific name (Grade A/B)
    print(f"      📍 Strategy 5: Global search + Grade A/B")
    for sci_name in species_info['scientific'][:1]:
        query = f"{sci_name} q:A,B"
        results = search_xeno_canto(query)
        print(f"         {sci_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 6: Genus-level search (get any species in genus)
    print(f"      📍 Strategy 6: Genus-level search")
    query = f"gen:{species_info['genus_only']} cnt:India"
    results = search_xeno_canto(query)
    print(f"         Genus {species_info['genus_only']}: {len(results)} found")
    all_results.extend(results)
    if len(all_results) >= RECORDINGS_PER_SPECIES:
        return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 7: Global search any quality
    print(f"      📍 Strategy 7: Global search (any quality)")
    for sci_name in species_info['scientific']:
        query = f"{sci_name}"
        results = search_xeno_canto(query)
        print(f"         {sci_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    # Strategy 8: Common names global
    print(f"      📍 Strategy 8: Common names (global)")
    for common_name in species_info['common']:
        query = f"{common_name}"
        results = search_xeno_canto(query)
        print(f"         {common_name}: {len(results)} found")
        all_results.extend(results)
        if len(all_results) >= RECORDINGS_PER_SPECIES:
            return all_results[:RECORDINGS_PER_SPECIES]
    
    return all_results

def main():
    print(f"\n🎯 Targeting {len(MISSING_SPECIES)} species with no recordings")
    print(f"   Target: {RECORDINGS_PER_SPECIES} recordings per species")
    
    for species in MISSING_SPECIES.keys():
        print(f"   - {species}")
    
    print("\n" + "=" * 80)
    
    successful = 0
    partial_success = 0
    still_missing = []
    total_downloaded = 0
    
    for idx, (folder_name, species_info) in enumerate(MISSING_SPECIES.items(), 1):
        print(f"\n[{idx}/{len(MISSING_SPECIES)}] {folder_name}")
        print(f"   Scientific: {', '.join(species_info['scientific'])}")
        print(f"   💡 {species_info['notes']}")
        
        # Create sounds directory
        sounds_dir = os.path.join(BASE_DATA_DIR, folder_name, "sounds")
        os.makedirs(sounds_dir, exist_ok=True)
        
        # Progressive search
        print(f"   🔍 Starting progressive search...")
        recordings = search_with_progressive_relaxation(species_info)
        
        print(f"\n   📊 Total found: {len(recordings)} recordings")
        
        if len(recordings) == 0:
            print(f"   ❌ No recordings found after all strategies")
            still_missing.append(folder_name)
            continue
        
        # Download recordings
        downloaded = 0
        metadata_list = []
        
        print(f"   ⬇️  Downloading...")
        for i, recording in enumerate(recordings[:RECORDINGS_PER_SPECIES]):
            output_path = os.path.join(sounds_dir, recording['filename'])
            
            if os.path.exists(output_path):
                print(f"      [{i+1:2d}] {recording['filename']} (exists)")
                downloaded += 1
                continue
            
            print(f"      [{i+1:2d}] {recording['filename']}...", end=' ')
            
            if download_audio(recording, output_path):
                print("✅")
                downloaded += 1
                total_downloaded += 1
                metadata_list.append(recording)
                time.sleep(1)
            else:
                print("❌")
        
        # Save metadata with license attribution
        if metadata_list:
            metadata_path = os.path.join(sounds_dir, "metadata.json")
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "species": folder_name,
                    "scientific_names": species_info['scientific'],
                    "common_names": species_info['common'],
                    "download_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "total_recordings": downloaded,
                    "usage": "Academic research only - non-commercial",
                    "note": "All recordings from Xeno-canto.org - Creative Commons licensed",
                    "attribution_required": True,
                    "recordings": metadata_list
                }, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Downloaded {downloaded} files to: {sounds_dir}")
        
        if downloaded >= RECORDINGS_PER_SPECIES:
            successful += 1
        elif downloaded > 0:
            partial_success += 1
        else:
            still_missing.append(folder_name)
    
    # Final summary
    print("\n" + "=" * 80)
    print("📊 TARGETED DOWNLOAD COMPLETE!")
    print("=" * 80)
    print(f"\n✅ Results:")
    print(f"   Full success (≥{RECORDINGS_PER_SPECIES}): {successful} species")
    print(f"   Partial success (1-{RECORDINGS_PER_SPECIES-1}): {partial_success} species")
    print(f"   Still missing: {len(still_missing)} species")
    print(f"   Total new files: {total_downloaded}")
    
    if still_missing:
        print(f"\n⚠️  Species still with no recordings:")
        for species in still_missing:
            print(f"   - {species}")
            print(f"     Try manual download from:")
            print(f"     → https://xeno-canto.org/explore?query={MISSING_SPECIES[species]['scientific'][0].replace(' ', '+')}")
            print(f"     → https://search.macaulaylibrary.org/catalog?searchField=species&q={MISSING_SPECIES[species]['scientific'][0]}")
    
    print(f"\n📁 Files saved in: {BASE_DATA_DIR}\\[species]\\sounds\\")
    
    if successful + partial_success > 0:
        print(f"\n✨ Ready for next step!")
        if partial_success > 0 or still_missing:
            print(f"   Consider running: python augment_audio_dataset.py")
    
    print("\n💡 For remaining species, try:")
    print("   1. Manual download from Macaulay Library")
    print("   2. Check YouTube (CC-licensed only)")
    print("   3. Use data augmentation on existing recordings")

if __name__ == "__main__":
    main()