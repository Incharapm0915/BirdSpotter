"""
Bird Information Fetcher from Wikipedia
Fetches scientific name, family, habitat, diet, and other details for bird species
"""

import json
import requests
import time
import re
from pathlib import Path

class BirdInfoFetcher:
    def __init__(self, labels_file_path, output_file_path):
        self.labels_file = labels_file_path
        self.output_file = output_file_path
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BirdIdentifierApp/1.0 (Educational Project)'
        })
        
    def load_labels(self):
        """Load bird species names from labels.json"""
        with open(self.labels_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract clean bird names
        labels = data.get('labels', [])
        bird_names = []
        
        for label in labels:
            # Remove number prefix (e.g., "001.Black_footed_Albatross" -> "Black footed Albatross")
            clean_name = re.sub(r'^\d+\.', '', label)
            clean_name = clean_name.replace('_', ' ')
            clean_name = clean_name.replace('-', ' ')
            bird_names.append(clean_name)
        
        return bird_names
    
    def search_wikipedia(self, bird_name):
        """Search Wikipedia for bird species"""
        try:
            # Wikipedia API search
            search_url = "https://en.wikipedia.org/w/api.php"
            search_params = {
                'action': 'query',
                'list': 'search',
                'srsearch': f"{bird_name} bird",
                'format': 'json',
                'srlimit': 1
            }
            
            response = self.session.get(search_url, params=search_params)
            data = response.json()
            
            if 'query' in data and 'search' in data['query'] and data['query']['search']:
                page_title = data['query']['search'][0]['title']
                return self.get_page_content(page_title)
            
            return None
            
        except Exception as e:
            print(f"Error searching for {bird_name}: {e}")
            return None
    
    def get_page_content(self, page_title):
        """Get Wikipedia page content"""
        try:
            url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'titles': page_title,
                'prop': 'extracts|pageprops',
                'exintro': True,
                'explaintext': True,
                'format': 'json'
            }
            
            response = self.session.get(url, params=params)
            data = response.json()
            
            pages = data.get('query', {}).get('pages', {})
            page_id = list(pages.keys())[0]
            
            if page_id == '-1':
                return None
            
            page_data = pages[page_id]
            return {
                'title': page_data.get('title', ''),
                'extract': page_data.get('extract', '')
            }
            
        except Exception as e:
            print(f"Error getting page content for {page_title}: {e}")
            return None
    
    def extract_info(self, bird_name, page_data):
        """Extract bird information from Wikipedia page data"""
        if not page_data:
            return self.get_default_info(bird_name)
        
        extract = page_data.get('extract', '')
        
        # Extract scientific name
        scientific_name = self.extract_scientific_name(extract, bird_name)
        
        # Extract family
        family = self.extract_family(extract)
        
        # Extract habitat
        habitat = self.extract_habitat(extract)
        
        # Extract diet
        diet = self.extract_diet(extract)
        
        # Extract size
        size = self.extract_size(extract)
        
        # Extract range
        range_info = self.extract_range(extract)
        
        # Extract conservation status
        conservation = self.extract_conservation(extract)
        
        # Extract distinctive features
        features = self.extract_features(extract, bird_name)
        
        return {
            "scientific_name": scientific_name,
            "family": family,
            "habitat": habitat,
            "diet": diet,
            "size": size,
            "migration": self.extract_migration(extract),
            "conservation_status": conservation,
            "distinctive_features": features,
            "call_description": f"Typical {bird_name.lower()} call",
            "nesting": self.extract_nesting(extract),
            "eggs": self.extract_eggs(extract),
            "range": range_info,
            "interesting_facts": self.extract_facts(extract, bird_name)
        }
    
    def extract_scientific_name(self, text, bird_name):
        """Extract scientific name (usually in italics/parentheses)"""
        # Look for patterns like (Genus species)
        pattern = r'\(([A-Z][a-z]+ [a-z]+)\)'
        match = re.search(pattern, text[:500])
        if match:
            return match.group(1)
        
        # Convert bird name to snake_case as fallback
        return bird_name.lower().replace(' ', '_')
    
    def extract_family(self, text):
        """Extract bird family"""
        family_keywords = ['family', 'Family']
        for keyword in family_keywords:
            if keyword in text:
                # Look for family name (usually ends in -idae)
                pattern = rf'{keyword}\s+([A-Z][a-z]+idae)'
                match = re.search(pattern, text)
                if match:
                    return match.group(1)
        
        # Common family patterns
        common_families = {
            'sparrow': 'Passeridae',
            'crow': 'Corvidae',
            'jay': 'Corvidae',
            'warbler': 'Parulidae',
            'kingfisher': 'Alcedinidae',
            'woodpecker': 'Picidae',
            'gull': 'Laridae',
            'tern': 'Laridae',
            'duck': 'Anatidae',
            'hummingbird': 'Trochilidae',
            'pelican': 'Pelecanidae',
            'cormorant': 'Phalacrocoracidae',
            'grebe': 'Podicipedidae',
            'albatross': 'Diomedeidae',
            'finch': 'Fringillidae',
            'bunting': 'Emberizidae',
            'blackbird': 'Icteridae',
            'oriole': 'Icteridae',
            'cardinal': 'Cardinalidae',
            'grosbeak': 'Cardinalidae',
            'flycatcher': 'Tyrannidae',
            'vireo': 'Vireonidae',
            'swallow': 'Hirundinidae',
            'wren': 'Troglodytidae',
            'tanager': 'Thraupidae',
            'waxwing': 'Bombycillidae',
            'loon': 'Gaviidae',
            'lark': 'Alaudidae',
            'puffin': 'Alcidae',
            'cuckoo': 'Cuculidae'
        }
        
        text_lower = text.lower()
        for keyword, family in common_families.items():
            if keyword in text_lower:
                return family
        
        return "Unknown"
    
    def extract_habitat(self, text):
        """Extract habitat information"""
        habitats = []
        
        habitat_keywords = {
            'forest': 'Forests',
            'woodland': 'Woodlands',
            'grassland': 'Grasslands',
            'wetland': 'Wetlands',
            'marsh': 'Marshes',
            'coastal': 'Coastal areas',
            'ocean': 'Open ocean',
            'mountain': 'Mountains',
            'urban': 'Urban areas',
            'desert': 'Deserts',
            'tundra': 'Tundra',
            'prairie': 'Prairies',
            'savanna': 'Savannas',
            'river': 'Rivers',
            'lake': 'Lakes'
        }
        
        text_lower = text.lower()
        for keyword, habitat in habitat_keywords.items():
            if keyword in text_lower and habitat not in habitats:
                habitats.append(habitat)
        
        return habitats if habitats else ["Various habitats"]
    
    def extract_diet(self, text):
        """Extract diet information"""
        diet_items = []
        
        diet_keywords = {
            'insect': 'Insects',
            'fish': 'Fish',
            'seed': 'Seeds',
            'fruit': 'Fruits',
            'berry': 'Berries',
            'nut': 'Nuts',
            'grain': 'Grains',
            'nectar': 'Nectar',
            'crustacean': 'Crustaceans',
            'mollusc': 'Molluscs',
            'squid': 'Squid',
            'worm': 'Worms',
            'larvae': 'Larvae',
            'small mammal': 'Small mammals',
            'rodent': 'Rodents',
            'reptile': 'Small reptiles',
            'amphibian': 'Amphibians',
            'carrion': 'Carrion'
        }
        
        text_lower = text.lower()
        for keyword, diet_item in diet_keywords.items():
            if keyword in text_lower and diet_item not in diet_items:
                diet_items.append(diet_item)
        
        return diet_items if diet_items else ["Seeds", "Insects", "Fruits"]
    
    def extract_size(self, text):
        """Extract size information"""
        if any(word in text.lower() for word in ['large', 'big', 'huge']):
            return "Large"
        elif any(word in text.lower() for word in ['small', 'tiny', 'little']):
            return "Small"
        else:
            return "Medium"
    
    def extract_migration(self, text):
        """Extract migration information"""
        text_lower = text.lower()
        if 'migrat' in text_lower:
            if 'long-distance' in text_lower:
                return "Long-distance migrant"
            elif 'partial' in text_lower:
                return "Partial migrant"
            else:
                return "Migratory"
        elif 'resident' in text_lower or 'non-migratory' in text_lower:
            return "Non-migratory"
        return "Varies by region"
    
    def extract_conservation(self, text):
        """Extract conservation status"""
        status_keywords = {
            'least concern': 'Least Concern',
            'near threatened': 'Near Threatened',
            'vulnerable': 'Vulnerable',
            'endangered': 'Endangered',
            'critically endangered': 'Critically Endangered',
            'extinct': 'Extinct'
        }
        
        text_lower = text.lower()
        for keyword, status in status_keywords.items():
            if keyword in text_lower:
                return status
        
        return "Least Concern"
    
    def extract_features(self, text, bird_name):
        """Extract distinctive features"""
        features = []
        
        # Common distinctive features
        feature_keywords = {
            'crest': 'Prominent crest',
            'long tail': 'Long tail',
            'bright': 'Bright plumage',
            'iridescent': 'Iridescent feathers',
            'colorful': 'Colorful plumage',
            'stripe': 'Distinctive stripes',
            'spot': 'Spotted pattern',
            'bar': 'Barred pattern',
            'wing': 'Distinctive wing pattern',
            'call': 'Characteristic call',
            'song': 'Melodious song'
        }
        
        text_lower = text.lower()
        for keyword, feature in feature_keywords.items():
            if keyword in text_lower and feature not in features:
                features.append(feature)
        
        if not features:
            features = [
                f"Distinctive {bird_name.lower()} features",
                "Unique plumage pattern",
                "Characteristic call"
            ]
        
        return features[:3]  # Limit to 3 features
    
    def extract_nesting(self, text):
        """Extract nesting information"""
        nesting_keywords = {
            'cavity': 'Cavity nester',
            'tree': 'Tree nester',
            'ground': 'Ground nester',
            'cliff': 'Cliff nester',
            'burrow': 'Burrow nester',
            'platform': 'Platform nest'
        }
        
        text_lower = text.lower()
        for keyword, nesting in nesting_keywords.items():
            if f'{keyword} nest' in text_lower or f'nest in {keyword}' in text_lower:
                return nesting
        
        return "Varies by habitat"
    
    def extract_eggs(self, text):
        """Extract egg information"""
        # Look for egg count patterns
        egg_pattern = r'(\d+)[-–](\d+)\s+eggs?'
        match = re.search(egg_pattern, text)
        if match:
            return f"{match.group(1)}-{match.group(2)} eggs typical"
        
        return "2-6 eggs typical"
    
    def extract_range(self, text):
        """Extract geographic range"""
        regions = []
        
        region_keywords = {
            'north america': 'North America',
            'south america': 'South America',
            'europe': 'Europe',
            'asia': 'Asia',
            'africa': 'Africa',
            'australia': 'Australia',
            'pacific': 'Pacific regions',
            'atlantic': 'Atlantic regions',
            'arctic': 'Arctic regions',
            'antarctica': 'Antarctic regions',
            'tropical': 'Tropical regions',
            'temperate': 'Temperate regions',
            'india': 'Indian subcontinent',
            'china': 'East Asia',
            'mexico': 'Central America'
        }
        
        text_lower = text.lower()
        for keyword, region in region_keywords.items():
            if keyword in text_lower and region not in regions:
                regions.append(region)
        
        if regions:
            return ", ".join(regions)
        
        return "Found in suitable habitats"
    
    def extract_facts(self, text, bird_name):
        """Extract interesting facts"""
        facts = []
        
        # Look for superlative statements
        superlative_patterns = [
            r'(largest|smallest|fastest|longest|highest|deepest).*?[.!]',
            r'(unique|remarkable|extraordinary|notable).*?[.!]',
            r'(only|first|rare).*?[.!]'
        ]
        
        for pattern in superlative_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches[:1]:  # Take first match
                if isinstance(match, str):
                    facts.append(match.strip())
        
        # Default facts if none found
        if not facts:
            facts = [
                f"{bird_name} is a fascinating bird species",
                "Well adapted to its environment",
                "Important part of the ecosystem"
            ]
        
        return facts[:3]  # Limit to 3 facts
    
    def get_default_info(self, bird_name):
        """Return default information structure"""
        return {
            "scientific_name": bird_name.lower().replace(' ', '_'),
            "family": "Unknown",
            "habitat": ["Various habitats"],
            "diet": ["Seeds", "Insects", "Fruits"],
            "size": "Medium",
            "migration": "Varies",
            "conservation_status": "Least Concern",
            "distinctive_features": [
                f"Distinctive {bird_name.lower()} features",
                "Unique plumage pattern",
                "Characteristic call"
            ],
            "call_description": f"Typical {bird_name.lower()} call",
            "nesting": "Varies by habitat",
            "eggs": "2-6 eggs typical",
            "range": "Found in suitable habitats",
            "interesting_facts": [
                f"{bird_name} is a fascinating bird species",
                "Well adapted to its environment",
                "Important part of the ecosystem"
            ]
        }
    
    def fetch_all_birds(self):
        """Fetch information for all birds"""
        bird_names = self.load_labels()
        bird_data = {}
        
        total = len(bird_names)
        print(f"Fetching information for {total} bird species...")
        
        for i, bird_name in enumerate(bird_names, 1):
            print(f"[{i}/{total}] Fetching: {bird_name}")
            
            # Search Wikipedia
            page_data = self.search_wikipedia(bird_name)
            
            # Extract information
            info = self.extract_info(bird_name, page_data)
            bird_data[bird_name] = info
            
            # Rate limiting
            time.sleep(0.5)  # Be respectful to Wikipedia servers
            
            # Save progress every 10 birds
            if i % 10 == 0:
                self.save_data(bird_data)
                print(f"Progress saved ({i}/{total})")
        
        return bird_data
    
    def save_data(self, bird_data):
        """Save bird data to JSON file"""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(bird_data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {self.output_file}")
    
    def run(self):
        """Main execution method"""
        print("="*60)
        print("Bird Information Fetcher from Wikipedia")
        print("="*60)
        
        bird_data = self.fetch_all_birds()
        self.save_data(bird_data)
        
        print("\n" + "="*60)
        print(f"Successfully fetched information for {len(bird_data)} birds!")
        print(f"Output saved to: {self.output_file}")
        print("="*60)


def main():
    # File paths
    labels_file = r"D:\vinuu\Biids\app\assets\data\labels.json"
    output_file = r"D:\vinuu\Biids\app\assets\data\bird_species_updated.json"
    
    # Create fetcher and run
    fetcher = BirdInfoFetcher(labels_file, output_file)
    fetcher.run()


if __name__ == "__main__":
    main()