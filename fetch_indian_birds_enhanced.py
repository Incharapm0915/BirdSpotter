"""
Enhanced Indian Bird Information Scraper with Image Downloads
Fetches comprehensive data + downloads images from multiple sources
"""

import requests
import json
import time
import os
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
import re
from pathlib import Path

# Your 26 Indian bird species with scientific names
INDIAN_BIRDS = {
    "Asian-Green-Bee-Eater": "Merops orientalis",
    "Brown-Headed-Barbet": "Psilopogon zeylanicus",
    "Cattle-Egret": "Bubulcus ibis",
    "Common-Kingfisher": "Alcedo atthis",
    "Common-Myna": "Acridotheres tristis",
    "Common-Rosefinch": "Carpodacus erythrinus",
    "Common-Tailorbird": "Orthotomus sutorius",
    "Coppersmith-Barbet": "Psilopogon haemacephalus",
    "Forest-Wagtail": "Dendronanthus indicus",
    "Gray-Wagtail": "Motacilla cinerea",
    "Hoopoe": "Upupa epops",
    "House-Crow": "Corvus splendens",
    "Indian-Grey-Hornbill": "Ocyceros birostris",
    "Indian-Peacock": "Pavo cristatus",
    "Indian-Pitta": "Pitta brachyura",
    "Indian-Roller": "Coracias benghalensis",
    "Jungle-Babbler": "Argya striata",
    "Northern-Lapwing": "Vanellus vanellus",
    "Pigeon": "Columba livia",
    "Red-Wattled-Lapwing": "Vanellus indicus",
    "Ruddy-Shelduck": "Tadorna ferruginea",
    "Rufous-Treepie": "Dendrocitta vagabunda",
    "Sarus-Crane": "Antigone antigone",
    "White-Breasted-Kingfisher": "Halcyon smyrnensis",
    "White-Breasted-Waterhen": "Amaurornis phoenicurus",
    "White-Wagtail": "Motacilla alba"
}

OUTPUT_JSON = "indian_bird_species_complete.json"
IMAGE_DIR = "indian_bird_images"

class EnhancedBirdInfoFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        # Create image directory
        Path(IMAGE_DIR).mkdir(exist_ok=True)
    
    def fetch_wikipedia_comprehensive(self, common_name: str, scientific_name: str) -> Dict:
        """Fetch comprehensive Wikipedia data including infobox"""
        print(f"  📖 Wikipedia...")
        
        try:
            # Search for page
            search_url = "https://en.wikipedia.org/w/api.php"
            
            # Try common name first
            search_terms = [
                f'{common_name.replace("-", " ")}',
                scientific_name,
                f'{common_name.replace("-", " ")} bird',
            ]
            
            page_title = None
            for term in search_terms:
                params = {
                    'action': 'query',
                    'format': 'json',
                    'list': 'search',
                    'srsearch': term,
                    'srlimit': 1
                }
                
                response = self.session.get(search_url, params=params, timeout=10)
                data = response.json()
                
                if data.get('query', {}).get('search'):
                    page_title = data['query']['search'][0]['title']
                    break
            
            if not page_title:
                return {}
            
            # Get page content
            content_params = {
                'action': 'parse',
                'format': 'json',
                'page': page_title,
                'prop': 'text|images',
                'redirects': True
            }
            
            response = self.session.get(search_url, params=content_params, timeout=15)
            data = response.json()
            
            if 'parse' not in data:
                return {}
            
            html_content = data['parse']['text']['*']
            soup = BeautifulSoup(html_content, 'html.parser')
            
            info = {}
            
            # Extract from infobox
            infobox = soup.find('table', class_='infobox')
            if infobox:
                rows = infobox.find_all('tr')
                for row in rows:
                    header = row.find('th')
                    data_cell = row.find('td')
                    
                    if header and data_cell:
                        label = header.get_text().strip()
                        value = data_cell.get_text().strip()
                        
                        if 'Family' in label:
                            info['family'] = value.split('[')[0].strip()
                        elif 'Order' in label:
                            info['order'] = value.split('[')[0].strip()
                        elif 'Class' in label:
                            info['class'] = value.split('[')[0].strip()
                        elif 'Conservation' in label:
                            info['conservation_status'] = value.split('[')[0].strip()
            
            # Extract summary (first few paragraphs)
            paragraphs = soup.find_all('p', recursive=True)
            summary_parts = []
            
            for p in paragraphs[:5]:
                text = p.get_text().strip()
                # Skip empty or very short paragraphs
                if len(text) > 50:
                    # Remove citations
                    text = re.sub(r'\[\d+\]', '', text)
                    summary_parts.append(text)
            
            if summary_parts:
                info['summary'] = ' '.join(summary_parts[:3])  # First 3 good paragraphs
            
            # Get page URL
            info['wikipedia_url'] = f"https://en.wikipedia.org/wiki/{page_title.replace(' ', '_')}"
            
            # Get images
            image_params = {
                'action': 'query',
                'format': 'json',
                'titles': page_title,
                'prop': 'images|pageimages',
                'pithumbsize': 500,
                'pilimit': 10
            }
            
            img_response = self.session.get(search_url, params=image_params, timeout=10)
            img_data = img_response.json()
            
            pages = img_data.get('query', {}).get('pages', {})
            if pages:
                page = list(pages.values())[0]
                
                # Get thumbnail
                if 'thumbnail' in page:
                    info['thumbnail_url'] = page['thumbnail']['source']
                
                # Get all images
                images = page.get('images', [])
                image_urls = []
                
                for img in images[:5]:  # First 5 images
                    img_title = img['title']
                    if any(ext in img_title.lower() for ext in ['.jpg', '.jpeg', '.png']):
                        # Get actual image URL
                        img_url_params = {
                            'action': 'query',
                            'format': 'json',
                            'titles': img_title,
                            'prop': 'imageinfo',
                            'iiprop': 'url'
                        }
                        
                        img_url_response = self.session.get(search_url, params=img_url_params, timeout=10)
                        img_url_data = img_url_response.json()
                        
                        img_pages = img_url_data.get('query', {}).get('pages', {})
                        if img_pages:
                            img_page = list(img_pages.values())[0]
                            if 'imageinfo' in img_page:
                                image_urls.append(img_page['imageinfo'][0]['url'])
                
                if image_urls:
                    info['image_urls'] = image_urls
            
            return info
            
        except Exception as e:
            print(f"    ⚠️  Error: {e}")
            return {}
    
    def download_image(self, url: str, filename: str) -> bool:
        """Download an image from URL"""
        try:
            response = self.session.get(url, timeout=15, stream=True)
            if response.status_code == 200:
                filepath = os.path.join(IMAGE_DIR, filename)
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                return True
        except Exception as e:
            print(f"    ⚠️  Image download failed: {e}")
        return False
    
    def fetch_indian_biodiversity_info(self, scientific_name: str) -> Dict:
        """Fetch from India Biodiversity Portal"""
        print(f"  🇮🇳 India Biodiversity Portal...")
        
        try:
            # Search India Biodiversity Portal
            search_url = f"https://indiabiodiversity.org/biodiv/species/list"
            params = {
                'searchText': scientific_name,
                'mediaFilter': 'all'
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            
            # This is a simplified scraping - actual implementation would need more parsing
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                info = {}
                # Extract habitat info if available
                habitat_section = soup.find(text=re.compile('Habitat', re.I))
                if habitat_section:
                    info['india_habitat'] = 'Found in India'
                
                return info
            
        except Exception as e:
            print(f"    ⚠️  Error: {e}")
        
        return {}
    
    def extract_characteristics(self, common_name: str, scientific_name: str, summary: str) -> Dict:
        """Enhanced characteristic extraction"""
        print(f"  🧠 Analyzing characteristics...")
        
        info = {}
        name_lower = common_name.lower()
        summary_lower = summary.lower() if summary else ''
        
        # Size classification
        if any(x in name_lower for x in ['bee-eater', 'tailorbird', 'wagtail']):
            info['size'] = 'Small (15-20 cm)'
        elif any(x in name_lower for x in ['kingfisher', 'barbet', 'roller', 'pitta']):
            info['size'] = 'Medium (25-35 cm)'
        elif any(x in name_lower for x in ['crane', 'peacock', 'egret']):
            info['size'] = 'Large (60-100+ cm)'
        elif any(x in name_lower for x in ['hornbill', 'treepie']):
            info['size'] = 'Medium-Large (40-60 cm)'
        else:
            info['size'] = 'Medium (20-30 cm)'
        
        # Habitat (Indian context)
        habitats = []
        
        if 'forest' in summary_lower or any(x in name_lower for x in ['pitta', 'barbet', 'babbler']):
            habitats.append('Forests and woodlands')
        
        if any(x in name_lower for x in ['kingfisher', 'wagtail', 'waterhen', 'egret', 'lapwing']):
            habitats.append('Near water bodies')
        
        if any(x in name_lower for x in ['myna', 'crow', 'pigeon', 'tailorbird']):
            habitats.append('Urban and suburban areas')
        
        if 'shelduck' in name_lower or 'crane' in name_lower:
            habitats.append('Wetlands and marshes')
        
        if 'grassland' in summary_lower or 'open' in summary_lower:
            habitats.append('Open grasslands')
        
        if not habitats:
            habitats = ['Various habitats across India']
        
        info['habitat'] = habitats
        
        # Diet based on bird type
        diet_map = {
            'bee-eater': ['Insects (especially bees and wasps)', 'Flying insects'],
            'barbet': ['Fruits', 'Figs', 'Berries', 'Insects'],
            'kingfisher': ['Small fish', 'Aquatic insects', 'Crustaceans'],
            'egret': ['Fish', 'Frogs', 'Aquatic invertebrates'],
            'myna': ['Omnivorous', 'Fruits', 'Insects', 'Human food scraps'],
            'crow': ['Omnivorous', 'Carrion', 'Insects', 'Seeds', 'Food waste'],
            'rosefinch': ['Seeds', 'Berries', 'Buds'],
            'tailorbird': ['Insects', 'Small spiders'],
            'wagtail': ['Insects', 'Small invertebrates'],
            'hoopoe': ['Insects', 'Grubs', 'Small reptiles'],
            'hornbill': ['Fruits', 'Small animals', 'Insects'],
            'peacock': ['Seeds', 'Grains', 'Insects', 'Small reptiles'],
            'pitta': ['Insects', 'Earthworms', 'Snails'],
            'roller': ['Insects', 'Small vertebrates'],
            'babbler': ['Insects', 'Small invertebrates', 'Berries'],
            'lapwing': ['Insects', 'Worms', 'Invertebrates'],
            'pigeon': ['Seeds', 'Grains', 'Fruits'],
            'shelduck': ['Aquatic plants', 'Small fish', 'Invertebrates'],
            'treepie': ['Omnivorous', 'Fruits', 'Insects', 'Small animals'],
            'crane': ['Fish', 'Frogs', 'Insects', 'Plant matter'],
            'waterhen': ['Aquatic vegetation', 'Insects', 'Small fish']
        }
        
        diet = []
        for key, value in diet_map.items():
            if key in name_lower:
                diet = value
                break
        
        if not diet:
            diet = ['Seeds', 'Insects', 'Fruits']
        
        info['diet'] = diet
        
        # Distinctive features
        features = []
        
        feature_map = {
            'green': 'Brilliant green plumage',
            'bee-eater': 'Long curved bill, bright colors',
            'barbet': 'Stout bill, colorful plumage',
            'kingfisher': 'Dagger-like bill, brilliant blue colors',
            'egret': 'Pure white plumage, long neck and legs',
            'peacock': 'Spectacular iridescent tail fan, metallic blue-green body',
            'hoopoe': 'Distinctive crest, zebra-striped wings',
            'hornbill': 'Large curved bill with casque',
            'roller': 'Brilliant blue wings visible in flight',
            'pitta': 'Short tail, bright multicolored plumage',
            'babbler': 'Brown plumage, gregarious behavior',
            'lapwing': 'Distinctive crest, wattles',
            'crow': 'All-black plumage, intelligent behavior',
            'myna': 'Yellow eye patch, yellow bill and legs',
            'wagtail': 'Long tail, constant wagging motion',
            'treepie': 'Long graduated tail, rufous body'
        }
        
        for key, value in feature_map.items():
            if key in name_lower:
                features.append(value)
        
        if 'white' in name_lower:
            features.append('White plumage or markings')
        if 'breasted' in name_lower:
            features.append('Distinctive breast coloration')
        
        if not features:
            features = [f'Characteristic features of {common_name.replace("-", " ")}']
        
        info['distinctive_features'] = features
        
        # Behavior and calls
        behavior_map = {
            'bee-eater': 'Often seen perched on wires, catches insects in aerial sallies',
            'kingfisher': 'Plunge-dives for fish, territorial',
            'peacock': 'Displays elaborate tail fan during courtship',
            'hoopoe': 'Probes ground for insects, distinctive "hoop-hoop" call',
            'babbler': 'Highly social, moves in noisy groups',
            'myna': 'Bold and aggressive, excellent mimic',
            'crow': 'Highly intelligent, social, adaptable',
            'wagtail': 'Constantly wags tail, walks rather than hops',
            'lapwing': 'Loud calls, aggressive when nesting',
            'roller': 'Spectacular aerial displays during breeding season'
        }
        
        for key, value in behavior_map.items():
            if key in name_lower:
                info['behavior'] = value
                break
        
        # Migration status
        if any(x in name_lower for x in ['wagtail', 'rosefinch', 'lapwing']) and 'northern' in summary_lower:
            info['migration'] = 'Winter visitor to India'
        elif any(x in name_lower for x in ['pitta']):
            info['migration'] = 'Summer visitor / Resident'
        else:
            info['migration'] = 'Resident (non-migratory)'
        
        # Indian distribution
        if 'indian' in name_lower:
            info['range'] = 'Endemic to Indian subcontinent / Common across India'
        else:
            info['range'] = 'Widely distributed across India and neighboring regions'
        
        # Conservation context
        if 'sarus' in name_lower:
            info['conservation_status'] = 'Vulnerable'
            info['conservation_note'] = 'Declining due to habitat loss'
        elif 'peacock' in name_lower:
            info['conservation_status'] = 'Least Concern'
            info['conservation_note'] = 'National bird of India, legally protected'
        else:
            info['conservation_status'] = 'Least Concern'
        
        # Nesting
        info['nesting'] = self._get_nesting_info(name_lower)
        info['eggs'] = '2-5 eggs typically'
        info['breeding_season'] = 'Varies by species and region (typically March-August)'
        
        return info
    
    def _get_nesting_info(self, name: str) -> str:
        """Get specific nesting information"""
        nesting_map = {
            'bee-eater': 'Excavates burrows in sandy banks',
            'barbet': 'Excavates holes in tree trunks',
            'kingfisher': 'Burrows in river banks or tree cavities',
            'tailorbird': 'Sews leaves together to form nest',
            'peacock': 'Ground nest in dense vegetation',
            'hornbill': 'Tree cavities, female seals herself in',
            'pitta': 'Domed nest on ground or low branches',
            'babbler': 'Cup-shaped nest in bushes',
            'woodpecker': 'Excavates holes in trees',
            'roller': 'Tree cavities or holes in banks',
            'treepie': 'Platform nest in trees',
            'crow': 'Stick nest in tall trees',
            'myna': 'Cavities in buildings or trees',
            'wagtail': 'Ground nest or rock crevices',
            'lapwing': 'Simple scrape on ground',
            'egret': 'Stick platform in trees (colonial)',
            'crane': 'Large nest platform in wetlands',
            'shelduck': 'Cavities or burrows',
            'waterhen': 'Platform nest in marsh vegetation'
        }
        
        for key, value in nesting_map.items():
            if key in name:
                return value
        
        return 'Builds nest in suitable habitat'
    
    def create_interesting_facts(self, common_name: str, summary: str, info: Dict) -> List[str]:
        """Generate interesting facts"""
        facts = []
        
        name = common_name.replace('-', ' ')
        
        # Add facts from summary
        if summary:
            sentences = summary.split('. ')
            for sent in sentences:
                if any(word in sent.lower() for word in ['known', 'famous', 'notable', 'unique', 'remarkable']):
                    if len(sent) > 30 and len(sent) < 200:
                        facts.append(sent.strip() + '.')
                        if len(facts) >= 2:
                            break
        
        # Add species-specific facts
        specific_facts = {
            'Peacock': 'The male peacock\'s train contains over 200 feathers and can span up to 5 feet.',
            'Hoopoe': 'The Hoopoe was chosen as the national bird of Israel.',
            'Kingfisher': 'Can spot prey from 50 feet away and dive at speeds up to 25 mph.',
            'Bee-Eater': 'Removes the stinger from bees by repeatedly hitting them against a perch.',
            'Hornbill': 'The female seals herself inside the nest cavity during incubation.',
            'Roller': 'Named for their acrobatic rolling flight displays.',
            'Tailorbird': 'Uses its bill as a needle to sew leaves together for its nest.',
            'Myna': 'Can mimic human speech and various sounds.',
            'Sarus Crane': 'The tallest flying bird in the world, standing up to 6 feet.',
            'Treepie': 'Often follows langur monkeys to catch insects they disturb.',
            'Pitta': 'Called the "Jewel of the Forest" due to brilliant colors.',
            'Babbler': 'Communicate using a complex system of calls within their groups.'
        }
        
        for key, fact in specific_facts.items():
            if key.lower() in common_name.lower():
                facts.insert(0, fact)
                break
        
        # Generic facts if not enough
        if len(facts) < 3:
            facts.extend([
                f'{name} is an important part of India\'s avian biodiversity.',
                f'Plays a vital role in the ecosystem.',
                f'Commonly observed in various parts of India.'
            ])
        
        return facts[:5]  # Return top 5 facts
    
    def fetch_complete_bird_info(self, common_name: str, scientific_name: str) -> Dict:
        """Fetch and compile all information"""
        print(f"\n{'='*70}")
        print(f"🦜 {common_name} ({scientific_name})")
        print(f"{'='*70}")
        
        # Initialize
        bird_info = {
            'common_name': common_name.replace('-', ' '),
            'scientific_name': scientific_name,
        }
        
        # Wikipedia (primary source)
        wiki_data = self.fetch_wikipedia_comprehensive(common_name, scientific_name)
        bird_info.update(wiki_data)
        time.sleep(1)
        
        # India Biodiversity Portal
        ibp_data = self.fetch_indian_biodiversity_info(scientific_name)
        bird_info.update(ibp_data)
        time.sleep(0.5)
        
        # Extract/infer characteristics
        characteristics = self.extract_characteristics(
            common_name,
            scientific_name,
            bird_info.get('summary', '')
        )
        
        # Merge without overwriting
        for key, value in characteristics.items():
            if key not in bird_info or not bird_info[key]:
                bird_info[key] = value
        
        # Create interesting facts
        bird_info['interesting_facts'] = self.create_interesting_facts(
            common_name,
            bird_info.get('summary', ''),
            bird_info
        )
        
        # Download primary image
        if bird_info.get('thumbnail_url'):
            filename = f"{common_name}.jpg"
            print(f"  📥 Downloading image...")
            if self.download_image(bird_info['thumbnail_url'], filename):
                bird_info['local_image'] = filename
                print(f"    ✅ Saved: {filename}")
        
        # Summary
        print(f"  ✅ Data collected:")
        print(f"     Family: {bird_info.get('family', 'N/A')}")
        print(f"     Size: {bird_info.get('size', 'N/A')}")
        print(f"     Summary: {len(bird_info.get('summary', ''))} chars")
        print(f"     Image: {'Yes' if bird_info.get('local_image') else 'No'}")
        
        return bird_info

def main():
    print("\n" + "="*80)
    print("🇮🇳 COMPREHENSIVE INDIAN BIRD INFORMATION SCRAPER")
    print("="*80)
    print(f"\n📊 Species to process: {len(INDIAN_BIRDS)}")
    print(f"📁 Output JSON: {OUTPUT_JSON}")
    print(f"📁 Image directory: {IMAGE_DIR}/")
    print("\n" + "="*80)
    
    fetcher = EnhancedBirdInfoFetcher()
    all_data = {}
    
    successful = 0
    failed = []
    
    for idx, (common_name, scientific_name) in enumerate(INDIAN_BIRDS.items(), 1):
        print(f"\n[{idx}/{len(INDIAN_BIRDS)}]")
        
        try:
            bird_data = fetcher.fetch_complete_bird_info(common_name, scientific_name)
            
            # Store with key format matching Flutter app
            key = common_name.replace('-', ' ')
            all_data[key] = bird_data
            
            successful += 1
            
        except Exception as e:
            print(f"  ❌ FAILED: {e}")
            failed.append(common_name)
        
        # Rate limiting
        time.sleep(2)
    
    # Save JSON
    print("\n" + "="*80)
    print("💾 Saving JSON file...")
    
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
    
    file_size = os.path.getsize(OUTPUT_JSON) / 1024
    print(f"✅ Saved: {OUTPUT_JSON} ({file_size:.1f} KB)")
    
    # Count images
    image_count = len([f for f in os.listdir(IMAGE_DIR) if f.endswith('.jpg')])
    print(f"✅ Downloaded {image_count} images to {IMAGE_DIR}/")
    
    # Final summary
    print("\n" + "="*80)
    print("📊 FINAL SUMMARY")
    print("="*80)
    print(f"✅ Successfully processed: {successful}/{len(INDIAN_BIRDS)}")
    print(f"📷 Images downloaded: {image_count}")
    print(f"📄 JSON file: {OUTPUT_JSON} ({file_size:.1f} KB)")
    
    if failed:
        print(f"\n❌ Failed ({len(failed)}):")
        for bird in failed:
            print(f"   - {bird}")
    
    print("\n" + "="*80)
    print("🎉 COMPLETE!")
    print("="*80)

if __name__ == "__main__":
    main()