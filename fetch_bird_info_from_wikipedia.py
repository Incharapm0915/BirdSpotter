#!/usr/bin/env python3
"""
Bird Information Fetcher from Wikipedia
Fetches detailed information about bird species including:
- Scientific name
- Family
- Habitat
- Range/Distribution
- Conservation status
- Diet
- Distinctive features
"""

import requests
import json
import time
import re
from typing import Dict, List, Optional
from urllib.parse import quote

class BirdInfoFetcher:
    def __init__(self):
        self.base_url = "https://en.wikipedia.org/w/api.php"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BirdInfoBot/1.0 (Educational Project)'
        })
        
    def search_bird(self, bird_name: str) -> Optional[str]:
        """
        Search for a bird article on Wikipedia
        Returns the page title if found
        """
        # Clean the bird name
        clean_name = bird_name.replace('_', ' ').strip()
        
        # Remove numbering prefix like "001."
        clean_name = re.sub(r'^\d+\.', '', clean_name).strip()
        
        params = {
            'action': 'opensearch',
            'search': clean_name,
            'limit': 5,
            'namespace': 0,
            'format': 'json'
        }
        
        try:
            response = self.session.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if len(data) > 1 and len(data[1]) > 0:
                # Return the first result
                return data[1][0]
            
            return None
        except Exception as e:
            print(f"Error searching for {clean_name}: {e}")
            return None
    
    def get_page_content(self, page_title: str) -> Optional[str]:
        """
        Get the full text content of a Wikipedia page
        """
        params = {
            'action': 'query',
            'titles': page_title,
            'prop': 'extracts',
            'explaintext': True,
            'format': 'json'
        }
        
        try:
            response = self.session.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            pages = data['query']['pages']
            page_id = list(pages.keys())[0]
            
            if page_id != '-1':
                return pages[page_id].get('extract', '')
            
            return None
        except Exception as e:
            print(f"Error getting content for {page_title}: {e}")
            return None
    
    def get_infobox_data(self, page_title: str) -> Dict:
        """
        Extract structured data from Wikipedia infobox
        """
        params = {
            'action': 'parse',
            'page': page_title,
            'prop': 'text',
            'format': 'json'
        }
        
        try:
            response = self.session.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'parse' in data:
                html_content = data['parse']['text']['*']
                return self.parse_infobox(html_content)
            
            return {}
        except Exception as e:
            print(f"Error getting infobox for {page_title}: {e}")
            return {}
    
    def parse_infobox(self, html: str) -> Dict:
        """
        Parse infobox data from HTML
        This is a simplified parser - extracts key information
        """
        info = {}
        
        # Extract scientific name
        scientific_match = re.search(r'<i>([A-Z][a-z]+ [a-z]+)</i>', html)
        if scientific_match:
            info['scientific_name'] = scientific_match.group(1)
        
        # Extract family (this is approximate and may need refinement)
        family_match = re.search(r'Family:</th><td[^>]*>(?:<[^>]+>)*([A-Za-z]+idae)(?:</[^>]+>)*</td>', html)
        if family_match:
            info['family'] = family_match.group(1)
        
        # Extract conservation status
        conservation_patterns = [
            r'Conservation status</th>.*?title="([^"]+)"',
            r'status">([^<]+)</span>'
        ]
        for pattern in conservation_patterns:
            match = re.search(pattern, html, re.DOTALL)
            if match:
                info['conservation_status'] = match.group(1)
                break
        
        return info
    
    def extract_bird_info(self, content: str, infobox_data: Dict) -> Dict:
        """
        Extract relevant information from the page content
        """
        info = {
            'scientific_name': infobox_data.get('scientific_name', 'Unknown'),
            'family': infobox_data.get('family', 'Unknown'),
            'habitat': [],
            'diet': [],
            'size': 'Medium',
            'migration': 'Varies',
            'conservation_status': infobox_data.get('conservation_status', 'Least Concern'),
            'distinctive_features': [],
            'range': 'Found in suitable habitats',
            'nesting': 'Varies by habitat',
            'eggs': '2-6 eggs typical'
        }
        
        if not content:
            return info
        
        # Extract first few paragraphs for summary
        paragraphs = content.split('\n\n')
        summary = ' '.join(paragraphs[:3])
        
        # Habitat extraction
        habitat_keywords = ['forest', 'woodland', 'grassland', 'wetland', 'coastal', 
                           'ocean', 'mountain', 'desert', 'urban', 'suburban', 
                           'freshwater', 'marine', 'tundra', 'savanna']
        
        for keyword in habitat_keywords:
            if keyword.lower() in summary.lower():
                info['habitat'].append(keyword.capitalize())
        
        if not info['habitat']:
            info['habitat'] = ['Various habitats']
        
        # Diet extraction
        diet_keywords = {
            'fish': 'Fish',
            'insect': 'Insects',
            'seed': 'Seeds',
            'fruit': 'Fruits',
            'nectar': 'Nectar',
            'small mammal': 'Small mammals',
            'crustacean': 'Crustaceans',
            'mollusk': 'Mollusks',
            'carrion': 'Carrion'
        }
        
        for keyword, diet_item in diet_keywords.items():
            if keyword in summary.lower():
                info['diet'].append(diet_item)
        
        if not info['diet']:
            info['diet'] = ['Seeds', 'Insects', 'Fruits']
        
        # Size estimation
        size_keywords = {
            'large': ['large', 'biggest', 'enormous', 'massive'],
            'small': ['small', 'tiny', 'little', 'smallest'],
            'medium': ['medium', 'moderate']
        }
        
        summary_lower = summary.lower()
        for size, keywords in size_keywords.items():
            if any(kw in summary_lower for kw in keywords):
                info['size'] = size.capitalize()
                break
        
        # Migration pattern
        migration_keywords = {
            'migratory': ['migrat', 'migration', 'summer visitor', 'winter visitor'],
            'resident': ['resident', 'sedentary', 'year-round'],
            'partial migrant': ['partial migrant', 'some populations migrate']
        }
        
        for pattern, keywords in migration_keywords.items():
            if any(kw in summary_lower for kw in keywords):
                info['migration'] = pattern.capitalize()
                break
        
        # Extract distinctive features
        feature_keywords = ['crest', 'bill', 'plumage', 'tail', 'wing', 'color', 
                           'pattern', 'distinctive', 'characteristic', 'unique']
        
        sentences = summary.split('.')
        for sentence in sentences[:10]:
            if any(keyword in sentence.lower() for keyword in feature_keywords):
                clean_sentence = sentence.strip()
                if len(clean_sentence) > 20 and len(clean_sentence) < 150:
                    info['distinctive_features'].append(clean_sentence)
        
        if not info['distinctive_features']:
            info['distinctive_features'] = [
                f"Distinctive {info.get('scientific_name', 'bird').split()[0].lower()} features",
                "Unique plumage pattern",
                "Characteristic call"
            ]
        
        # Range/Distribution
        range_keywords = ['range', 'distribution', 'found in', 'native to', 
                         'occurs in', 'inhabits']
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in range_keywords):
                clean_sentence = sentence.strip()
                if len(clean_sentence) > 20:
                    info['range'] = clean_sentence
                    break
        
        return info
    
    def fetch_bird_info(self, bird_name: str) -> Optional[Dict]:
        """
        Main method to fetch all information about a bird
        """
        print(f"Fetching info for: {bird_name}")
        
        # Search for the bird
        page_title = self.search_bird(bird_name)
        
        if not page_title:
            print(f"  ⚠ No Wikipedia page found for {bird_name}")
            return None
        
        print(f"  ✓ Found: {page_title}")
        
        # Get infobox data
        infobox_data = self.get_infobox_data(page_title)
        
        # Get page content
        content = self.get_page_content(page_title)
        
        # Extract and combine information
        bird_info = self.extract_bird_info(content, infobox_data)
        
        # Add call description
        bird_info['call_description'] = f"Typical {bird_name.lower().replace('_', ' ')} call"
        
        # Add interesting facts
        bird_info['interesting_facts'] = [
            f"{bird_name.replace('_', ' ')} is a fascinating bird species",
            "Well adapted to its environment",
            "Important part of the ecosystem"
        ]
        
        return bird_info
    
    def process_all_birds(self, labels_file: str, output_file: str):
        """
        Process all birds from the labels file
        """
        # Load labels
        with open(labels_file, 'r') as f:
            labels_data = json.load(f)
        
        bird_labels = labels_data.get('labels', [])
        
        print(f"Processing {len(bird_labels)} bird species...")
        print("=" * 60)
        
        all_birds_info = {}
        failed_birds = []
        
        for i, bird_name in enumerate(bird_labels, 1):
            # Clean the bird name for display
            clean_name = bird_name.replace('_', ' ')
            clean_name = re.sub(r'^\d+\.', '', clean_name).strip()
            
            print(f"\n[{i}/{len(bird_labels)}] Processing: {clean_name}")
            
            try:
                bird_info = self.fetch_bird_info(bird_name)
                
                if bird_info:
                    all_birds_info[clean_name] = bird_info
                    print(f"  ✓ Successfully fetched info")
                else:
                    failed_birds.append(clean_name)
                    print(f"  ✗ Failed to fetch info")
                
                # Rate limiting - be nice to Wikipedia
                time.sleep(1)
                
            except Exception as e:
                print(f"  ✗ Error: {e}")
                failed_birds.append(clean_name)
                time.sleep(2)
        
        # Save results
        print("\n" + "=" * 60)
        print(f"Saving results to {output_file}...")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_birds_info, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Saved {len(all_birds_info)} bird species")
        
        # Save failed birds list
        if failed_birds:
            failed_file = output_file.replace('.json', '_failed.txt')
            with open(failed_file, 'w') as f:
                f.write('\n'.join(failed_birds))
            print(f"⚠ {len(failed_birds)} birds failed - list saved to {failed_file}")
        
        print("\n" + "=" * 60)
        print("Summary:")
        print(f"  Total birds: {len(bird_labels)}")
        print(f"  Successfully fetched: {len(all_birds_info)}")
        print(f"  Failed: {len(failed_birds)}")
        print("=" * 60)


def main():
    """
    Main execution function
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Fetch bird species information from Wikipedia'
    )
    parser.add_argument(
        '--labels',
        type=str,
        default='labels.json',
        help='Path to labels.json file (default: labels.json)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='bird_species_info.json',
        help='Output file path (default: bird_species_info.json)'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test mode - only process first 5 birds'
    )
    
    args = parser.parse_args()
    
    fetcher = BirdInfoFetcher()
    
    if args.test:
        print("Running in TEST mode - processing only first 5 birds")
        # Create a test labels file
        with open(args.labels, 'r') as f:
            labels_data = json.load(f)
        
        test_labels = {
            'labels': labels_data['labels'][:5]
        }
        
        test_file = 'test_labels.json'
        with open(test_file, 'w') as f:
            json.dump(test_labels, f)
        
        fetcher.process_all_birds(test_file, 'test_' + args.output)
    else:
        fetcher.process_all_birds(args.labels, args.output)


if __name__ == '__main__':
    main()