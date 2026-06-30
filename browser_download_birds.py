"""
Browser Automation for Xeno-canto Audio Download
Uses Selenium to automatically download bird recordings

🎓 ACADEMIC USE ONLY - NON-COMMERCIAL

Requirements:
pip install selenium webdriver-manager

Usage:
python browser_download_birds.py
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
import shutil

# Configuration
BASE_DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
DOWNLOAD_DIR = r"D:\vinuu\Biids\temp_downloads"  # Temporary download location
RECORDINGS_PER_SPECIES = 12
WAIT_TIME = 5  # seconds between downloads

print("=" * 80)
print("🌐 Browser Automation for Missing Bird Audio")
print("=" * 80)

# Missing species with Xeno-canto search URLs
MISSING_SPECIES = {
    "Cattle-Egret": {
        "urls": [
            "https://xeno-canto.org/explore?query=Bubulcus+ibis+cnt%3A%22India%22",
            "https://xeno-canto.org/explore?query=Bubulcus+coromandus",
            "https://xeno-canto.org/explore?query=cattle+egret+asia"
        ],
        "fallback": "https://xeno-canto.org/species/Bubulcus-ibis"
    },
    "Common-Kingfisher": {
        "urls": [
            "https://xeno-canto.org/explore?query=Alcedo+atthis+cnt%3A%22India%22",
            "https://xeno-canto.org/explore?query=Alcedo+atthis+bengalensis",
            "https://xeno-canto.org/explore?query=common+kingfisher+india"
        ],
        "fallback": "https://xeno-canto.org/species/Alcedo-atthis"
    },
    "Common-Rosefinch": {
        "urls": [
            "https://xeno-canto.org/explore?query=Carpodacus+erythrinus+cnt%3A%22India%22",
            "https://xeno-canto.org/explore?query=Carpodacus+erythrinus",
            "https://xeno-canto.org/explore?query=rosefinch+india"
        ],
        "fallback": "https://xeno-canto.org/species/Carpodacus-erythrinus"
    },
    "Forest-Wagtail": {
        "urls": [
            "https://xeno-canto.org/explore?query=Dendronanthus+indicus",
            "https://xeno-canto.org/explore?query=forest+wagtail",
            "https://xeno-canto.org/explore?query=Motacilla+indica"
        ],
        "fallback": "https://xeno-canto.org/species/Dendronanthus-indicus"
    },
    "Gray-Wagtail": {
        "urls": [
            "https://xeno-canto.org/explore?query=Motacilla+cinerea+cnt%3A%22India%22",
            "https://xeno-canto.org/explore?query=Motacilla+cinerea",
            "https://xeno-canto.org/explore?query=grey+wagtail"
        ],
        "fallback": "https://xeno-canto.org/species/Motacilla-cinerea"
    },
    "Northern-Lapwing": {
        "urls": [
            "https://xeno-canto.org/explore?query=Vanellus+vanellus",
            "https://xeno-canto.org/explore?query=northern+lapwing",
            "https://xeno-canto.org/explore?query=peewit"
        ],
        "fallback": "https://xeno-canto.org/species/Vanellus-vanellus"
    },
    "Ruddy-Shelduck": {
        "urls": [
            "https://xeno-canto.org/explore?query=Tadorna+ferruginea+cnt%3A%22India%22",
            "https://xeno-canto.org/explore?query=Tadorna+ferruginea",
            "https://xeno-canto.org/explore?query=ruddy+shelduck"
        ],
        "fallback": "https://xeno-canto.org/species/Tadorna-ferruginea"
    },
    "Sarus-Crane": {
        "urls": [
            "https://xeno-canto.org/explore?query=Antigone+antigone",
            "https://xeno-canto.org/explore?query=Grus+antigone",
            "https://xeno-canto.org/explore?query=sarus+crane"
        ],
        "fallback": "https://xeno-canto.org/species/Antigone-antigone"
    },
    "White-Wagtail": {
        "urls": [
            "https://xeno-canto.org/explore?query=Motacilla+alba+cnt%3A%22India%22",
            "https://xeno-canto.org/explore?query=Motacilla+alba",
            "https://xeno-canto.org/explore?query=white+wagtail"
        ],
        "fallback": "https://xeno-canto.org/species/Motacilla-alba"
    }
}

def setup_browser():
    """Setup Chrome browser with download preferences"""
    
    # Create download directory
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    
    # Chrome options
    chrome_options = Options()
    
    # Set download directory
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    chrome_options.add_experimental_option("prefs", prefs)
    
    # Optional: Run in headless mode (no GUI)
    # chrome_options.add_argument("--headless")
    
    # Initialize driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    return driver

def download_from_xeno_canto(driver, species_name, urls, target_count):
    """Download recordings from Xeno-canto using browser automation"""
    
    print(f"\n🔍 Searching for {species_name}...")
    downloaded_files = []
    
    for url_idx, url in enumerate(urls):
        if len(downloaded_files) >= target_count:
            break
        
        print(f"   📍 Strategy {url_idx + 1}: {url}")
        
        try:
            # Navigate to search page
            driver.get(url)
            time.sleep(3)  # Wait for page load
            
            # Wait for results
            wait = WebDriverWait(driver, 10)
            
            # Find all play buttons/download links
            # Xeno-canto structure: look for recording cards
            recordings = driver.find_elements(By.CLASS_NAME, "recording-row")
            
            if not recordings:
                print(f"      ⚠️ No recordings found")
                continue
            
            print(f"      ✅ Found {len(recordings)} recordings")
            
            # Download recordings
            for idx, recording in enumerate(recordings[:target_count]):
                if len(downloaded_files) >= target_count:
                    break
                
                try:
                    # Find download link in recording row
                    download_link = recording.find_element(By.CSS_SELECTOR, "a[href*='.mp3']")
                    recording_id = recording.get_attribute("data-id") or f"unknown_{idx}"
                    
                    print(f"      [{len(downloaded_files)+1}/{target_count}] Downloading XC{recording_id}...", end=' ')
                    
                    # Click download (opens in new tab or downloads directly)
                    download_url = download_link.get_attribute("href")
                    
                    # Open in new tab
                    driver.execute_script(f"window.open('{download_url}', '_blank');")
                    time.sleep(2)
                    
                    # Switch back to main tab
                    driver.switch_to.window(driver.window_handles[0])
                    
                    # Wait for download
                    time.sleep(WAIT_TIME)
                    
                    downloaded_files.append({
                        'id': recording_id,
                        'url': download_url,
                        'filename': f"XC{recording_id}.mp3"
                    })
                    
                    print("✅")
                    
                except Exception as e:
                    print(f"❌ ({str(e)[:50]})")
                    continue
            
            if len(downloaded_files) >= target_count:
                break
                
        except Exception as e:
            print(f"      ❌ Error: {str(e)[:100]}")
            continue
    
    return downloaded_files

def move_downloads_to_species_folder(species_name, downloaded_files):
    """Move downloaded files to species sounds folder"""
    
    sounds_dir = os.path.join(BASE_DATA_DIR, species_name, "sounds")
    os.makedirs(sounds_dir, exist_ok=True)
    
    moved_count = 0
    
    # Find downloaded MP3 files in temp directory
    temp_files = [f for f in os.listdir(DOWNLOAD_DIR) if f.endswith('.mp3')]
    
    print(f"\n   📦 Moving {len(temp_files)} files to {sounds_dir}")
    
    for idx, temp_file in enumerate(temp_files[:RECORDINGS_PER_SPECIES]):
        src = os.path.join(DOWNLOAD_DIR, temp_file)
        
        # Rename to standard format if possible
        if idx < len(downloaded_files):
            dest_filename = downloaded_files[idx]['filename']
        else:
            dest_filename = temp_file
        
        dest = os.path.join(sounds_dir, dest_filename)
        
        try:
            shutil.move(src, dest)
            moved_count += 1
            print(f"      ✅ {dest_filename}")
        except Exception as e:
            print(f"      ❌ {dest_filename}: {e}")
    
    return moved_count

def cleanup_temp_downloads():
    """Clean up temporary download directory"""
    try:
        if os.path.exists(DOWNLOAD_DIR):
            for file in os.listdir(DOWNLOAD_DIR):
                os.remove(os.path.join(DOWNLOAD_DIR, file))
    except:
        pass

def main():
    print(f"\n🎯 Targeting {len(MISSING_SPECIES)} species")
    print(f"   Download location: {DOWNLOAD_DIR}")
    print(f"   Target: {RECORDINGS_PER_SPECIES} recordings per species")
    print("\n⚙️  Setting up browser automation...")
    
    # Setup browser
    driver = setup_browser()
    
    try:
        successful = 0
        partial = 0
        failed = []
        
        for idx, (species_name, info) in enumerate(MISSING_SPECIES.items(), 1):
            print(f"\n{'='*80}")
            print(f"[{idx}/{len(MISSING_SPECIES)}] {species_name}")
            print(f"{'='*80}")
            
            # Clean up temp directory before downloading
            cleanup_temp_downloads()
            
            # Download recordings
            downloaded = download_from_xeno_canto(
                driver, 
                species_name, 
                info['urls'],
                RECORDINGS_PER_SPECIES
            )
            
            # Move files to species folder
            if downloaded:
                moved = move_downloads_to_species_folder(species_name, downloaded)
                
                if moved >= RECORDINGS_PER_SPECIES:
                    print(f"   ✅ SUCCESS: {moved} recordings")
                    successful += 1
                elif moved > 0:
                    print(f"   ⚠️  PARTIAL: {moved} recordings (need {RECORDINGS_PER_SPECIES - moved} more)")
                    partial += 1
                else:
                    print(f"   ❌ FAILED: No files moved")
                    failed.append(species_name)
            else:
                print(f"   ❌ FAILED: No downloads")
                failed.append(species_name)
            
            # Wait between species
            time.sleep(3)
        
        # Final summary
        print("\n" + "=" * 80)
        print("🎉 BROWSER AUTOMATION COMPLETE!")
        print("=" * 80)
        print(f"\n📊 Results:")
        print(f"   ✅ Successful: {successful} species")
        print(f"   ⚠️  Partial: {partial} species")
        print(f"   ❌ Failed: {len(failed)} species")
        
        if failed:
            print(f"\n⚠️  Species still missing:")
            for species in failed:
                print(f"   - {species}")
                print(f"     Manual download: {MISSING_SPECIES[species]['fallback']}")
        
        print(f"\n💡 Next steps:")
        if partial or failed:
            print(f"   1. Run augmentation: python augment_audio_dataset.py")
        print(f"   2. Train audio model: python train_audio_model.py")
        
    finally:
        print("\n🔒 Closing browser...")
        driver.quit()
        cleanup_temp_downloads()
        print("   ✅ Done!")

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("⚠️  IMPORTANT NOTES:")
    print("=" * 80)
    print("1. This will open Chrome browser windows")
    print("2. DO NOT close the browser manually")
    print("3. Downloads will happen automatically")
    print("4. This may take 10-15 minutes")
    print("5. Keep your computer awake")
    print("\nPress Ctrl+C to cancel...")
    print("=" * 80)
    
    time.sleep(5)
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()