#!/usr/bin/env python3
"""
Complete Bird Creator - Creates comprehensive JSON files for bird species
Automatically detects bird species from your existing dataset folder
Run this if JSON files are missing or need to be recreated
"""

import json
import os
from pathlib import Path
import re

def detect_bird_species_from_folders(dataset_path="bird_dataset"):
    """Automatically detect bird species from folder structure"""
    
    print(f"🔍 Scanning dataset folder: {dataset_path}")
    
    if not os.path.exists(dataset_path):
        print(f"❌ Dataset folder not found: {dataset_path}")
        print("💡 Please specify the correct path to your bird dataset folder")
        return []
    
    bird_species = []
    
    # Check common dataset structures
    possible_paths = [
        dataset_path,
        os.path.join(dataset_path, "train"),
        os.path.join(dataset_path, "training"),
        os.path.join(dataset_path, "data"),
        os.path.join(dataset_path, "images"),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            folders = [f for f in os.listdir(path) 
                      if os.path.isdir(os.path.join(path, f)) 
                      and not f.startswith('.')]
            
            if folders:
                print(f"📁 Found {len(folders)} bird species folders in: {path}")
                bird_species = folders
                break
    
    if not bird_species:
        print("❌ No bird species folders found!")
        print("💡 Expected folder structure:")
        print("   bird_dataset/")
        print("     ├── Species_Name_1/")
        print("     ├── Species_Name_2/")
        print("     └── Species_Name_3/")
        return []
    
    # Clean and format bird names
    cleaned_species = []
    for species in bird_species:
        cleaned_name = clean_folder_name_to_bird_name(species)
        cleaned_species.append(cleaned_name)
        print(f"   📋 {species} → {cleaned_name}")
    
    print(f"✅ Detected {len(cleaned_species)} bird species")
    return cleaned_species

def clean_folder_name_to_bird_name(folder_name):
    """Convert folder name to proper bird name format"""
    
    # Remove common prefixes/suffixes
    name = folder_name.strip()
    
    # Remove file extensions if any
    name = re.sub(r'\.(jpg|jpeg|png|bmp|tiff?)


def create_bird_families():
    """Create bird family classification data"""
    return {
        "Turdidae": {
            "common_name": "Thrushes",
            "characteristics": ["melodious songs", "ground foraging", "cup nests"],
            "examples": ["American Robin", "Hermit Thrush", "Wood Thrush"]
        },
        "Cardinalidae": {
            "common_name": "Cardinals and Grosbeaks",
            "characteristics": ["thick conical bills", "seed eating", "colorful plumage"],
            "examples": ["Northern Cardinal", "Rose-breasted Grosbeak", "Indigo Bunting"]
        },
        "Corvidae": {
            "common_name": "Crows and Jays",
            "characteristics": ["high intelligence", "social behavior", "omnivorous"],
            "examples": ["Blue Jay", "American Crow", "Common Raven"]
        },
        "Picidae": {
            "common_name": "Woodpeckers",
            "characteristics": ["strong bills", "climbing feet", "drum on wood"],
            "examples": ["Downy Woodpecker", "Pileated Woodpecker", "Northern Flicker"]
        },
        "Accipitridae": {
            "common_name": "Hawks and Eagles",
            "characteristics": ["sharp talons", "hooked bills", "keen eyesight"],
            "examples": ["Red-tailed Hawk", "Cooper's Hawk", "Bald Eagle"]
        },
        "Strigidae": {
            "common_name": "Typical Owls",
            "characteristics": ["nocturnal", "asymmetrical ears", "silent flight"],
            "examples": ["Great Horned Owl", "Barred Owl", "Screech Owl"]
        },
        "Trochilidae": {
            "common_name": "Hummingbirds",
            "characteristics": ["rapid wing beats", "nectar feeding", "hovering flight"],
            "examples": ["Ruby-throated Hummingbird", "Anna's Hummingbird", "Rufous Hummingbird"]
        }
    }

def create_habitat_data():
    """Create habitat classification data"""
    return {
        "forest": {
            "description": "Wooded areas with dense tree cover",
            "subtypes": ["deciduous forest", "coniferous forest", "mixed forest"],
            "common_birds": ["Wood Thrush", "Pileated Woodpecker", "Barred Owl"]
        },
        "wetland": {
            "description": "Areas with standing or flowing water",
            "subtypes": ["marshes", "swamps", "ponds", "lakes", "rivers"],
            "common_birds": ["Red-winged Blackbird", "Great Blue Heron", "Mallard"]
        },
        "grassland": {
            "description": "Open areas dominated by grasses",
            "subtypes": ["prairies", "meadows", "fields"],
            "common_birds": ["Eastern Meadowlark", "Bobolink", "Grasshopper Sparrow"]
        },
        "urban": {
            "description": "Human-dominated environments",
            "subtypes": ["cities", "suburbs", "parks"],
            "common_birds": ["House Sparrow", "Rock Pigeon", "European Starling"]
        },
        "desert": {
            "description": "Arid regions with sparse vegetation",
            "subtypes": ["hot desert", "cold desert", "scrubland"],
            "common_birds": ["Cactus Wren", "Roadrunner", "Gambel's Quail"]
        },
        "coastal": {
            "description": "Areas near oceans, seas, or large lakes",
            "subtypes": ["beaches", "rocky shores", "estuaries"],
            "common_birds": ["Seagulls", "Sandpipers", "Pelicans"]
        }
    }

def create_migration_patterns():
    """Create migration pattern data"""
    return {
        "resident": {
            "description": "Birds that stay in the same area year-round",
            "examples": ["Northern Cardinal", "House Sparrow", "Great Horned Owl"]
        },
        "short_distance": {
            "description": "Birds that migrate relatively short distances",
            "examples": ["American Robin", "Dark-eyed Junco", "Yellow-rumped Warbler"]
        },
        "long_distance": {
            "description": "Birds that migrate thousands of miles",
            "examples": ["Ruby-throated Hummingbird", "Bobolink", "Arctic Tern"]
        },
        "altitudinal": {
            "description": "Birds that migrate up and down mountains",
            "examples": ["Mountain species moving to valleys in winter"]
        },
        "irruptive": {
            "description": "Birds that migrate irregularly based on food availability",
            "examples": ["Pine Siskin", "Red Crossbill", "Snowy Owl"]
        }
    }

def save_json_files():
    """Save all data to JSON files"""
    
    # Create data directory if it doesn't exist
    os.makedirs("bird_data", exist_ok=True)
    
    # Create and save bird species data
    bird_species = create_comprehensive_bird_data()
    with open("bird_data/bird_species.json", "w", encoding="utf-8") as f:
        json.dump(bird_species, f, indent=2, ensure_ascii=False)
    
    # Create and save bird families data
    families = create_bird_families()
    with open("bird_data/bird_families.json", "w", encoding="utf-8") as f:
        json.dump(families, f, indent=2, ensure_ascii=False)
    
    # Create and save habitat data
    habitats = create_habitat_data()
    with open("bird_data/habitats.json", "w", encoding="utf-8") as f:
        json.dump(habitats, f, indent=2, ensure_ascii=False)
    
    # Create and save migration data
    migration = create_migration_patterns()
    with open("bird_data/migration_patterns.json", "w", encoding="utf-8") as f:
        json.dump(migration, f, indent=2, ensure_ascii=False)
    
    # Create labels list for training
    labels = list(bird_species.keys())
    with open("bird_data/labels.json", "w", encoding="utf-8") as f:
        json.dump(labels, f, indent=2, ensure_ascii=False)
    
    # Create class mapping
    class_mapping = {i: name for i, name in enumerate(labels)}
    reverse_mapping = {name: i for i, name in enumerate(labels)}
    
    mapping_data = {
        "class_to_name": class_mapping,
        "name_to_class": reverse_mapping,
        "num_classes": len(labels)
    }
    
    with open("bird_data/class_mapping.json", "w", encoding="utf-8") as f:
        json.dump(mapping_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Created JSON files with {len(bird_species)} bird species")
    print("📁 Files created in 'bird_data/' directory:")
    print("   - bird_species.json")
    print("   - bird_families.json") 
    print("   - habitats.json")
    print("   - migration_patterns.json")
    print("   - labels.json")
    print("   - class_mapping.json")

if __name__ == "__main__":
    print("🐦 Creating comprehensive bird data files...")
    save_json_files()
    print("✨ All JSON files created successfully!")
    print("\n📋 Next steps:")
    print("   1. Run dataset_preprocessor.py to prepare your image data")
    print("   2. Run complete_bird_training_pipeline.py to train the model"), '', name, flags=re.IGNORECASE)
    
    # Replace underscores and hyphens with spaces
    name = re.sub(r'[_-]+', ' ', name)
    
    # Remove numbers at the end (like "Robin_123")
    name = re.sub(r'\s*\d+\s*
            "distinctive_features": ["iridescent black plumage", "yellow bill in summer", "short tail"],
            "call_description": "varied whistles and mimicry",
            "nesting": "cavity nest in buildings or trees",
            "eggs": "4-6 pale blue eggs",
            "range": "Worldwide (introduced)"
        },
        # Raptors
        "Red-tailed Hawk": {
            "scientific_name": "Buteo jamaicensis",
            "family": "Accipitridae",
            "habitat": ["open country", "woodlands", "parks", "deserts"],
            "diet": ["small mammals", "birds", "reptiles", "amphibians"],
            "size": "large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["red tail", "dark belly band", "broad wings"],
            "call_description": "harsh descending scream",
            "nesting": "stick nest in tall tree",
            "eggs": "2-3 white eggs with brown markings",
            "range": "North America"
        },
        "Cooper's Hawk": {
            "scientific_name": "Accipiter cooperii",
            "family": "Accipitridae",
            "habitat": ["forests", "woodlands", "parks", "suburban areas"],
            "diet": ["medium-sized birds", "small mammals"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["blue-gray back", "rusty barred underparts", "rounded tail"],
            "call_description": "kak-kak-kak call",
            "nesting": "stick nest in tree fork",
            "eggs": "3-5 white to pale blue eggs",
            "range": "North America"
        },
        "Sharp-shinned Hawk": {
            "scientific_name": "Accipiter striatus",
            "family": "Accipitridae",
            "habitat": ["forests", "woodlands", "parks", "suburban areas"],
            "diet": ["small birds", "small mammals"],
            "size": "small-medium",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["blue-gray back", "rusty barred underparts", "square tail"],
            "call_description": "shrill kik-kik-kik",
            "nesting": "stick nest in conifer",
            "eggs": "4-5 white eggs with brown markings",
            "range": "North America"
        },
        "American Kestrel": {
            "scientific_name": "Falco sparverius",
            "family": "Falconidae",
            "habitat": ["open country", "farmland", "urban areas", "deserts"],
            "diet": ["insects", "small mammals", "small birds", "reptiles"],
            "size": "small",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["rusty back", "blue-gray wings", "facial markings"],
            "call_description": "killy-killy-killy",
            "nesting": "cavity nest in tree or building",
            "eggs": "4-5 white to pink eggs with brown spots",
            "range": "Americas"
        },
        "Bald Eagle": {
            "scientific_name": "Haliaeetus leucocephalus",
            "family": "Accipitridae",
            "habitat": ["near water bodies", "coasts", "rivers", "lakes"],
            "diet": ["fish", "waterfowl", "carrion", "small mammals"],
            "size": "very large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["white head and tail (adult)", "dark brown body", "yellow bill"],
            "call_description": "series of high-pitched whistles",
            "nesting": "large stick nest in tall tree",
            "eggs": "1-3 white eggs",
            "range": "North America"
        }
    }
    
    # Add 150+ more species to reach 200+
    additional_species = {
        # Waterfowl
        "Mallard": {
            "scientific_name": "Anas platyrhynchos",
            "family": "Anatidae",
            "habitat": ["ponds", "lakes", "rivers", "wetlands"],
            "diet": ["aquatic plants", "seeds", "insects", "small fish"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["green head (male)", "white collar", "blue speculum"],
            "call_description": "quack (female), raspy call (male)",
            "nesting": "ground nest near water",
            "eggs": "8-13 cream to greenish eggs",
            "range": "Northern Hemisphere"
        },
        "Canada Goose": {
            "scientific_name": "Branta canadensis",
            "family": "Anatidae",
            "habitat": ["lakes", "ponds", "rivers", "parks", "golf courses"],
            "diet": ["grasses", "aquatic plants", "seeds", "berries"],
            "size": "large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["black head and neck", "white cheek patch", "brown body"],
            "call_description": "honking call",
            "nesting": "ground nest near water",
            "eggs": "4-7 cream colored eggs",
            "range": "North America"
        },
        # Woodpeckers
        "Downy Woodpecker": {
            "scientific_name": "Picoides pubescens",
            "family": "Picidae",
            "habitat": ["deciduous forests", "parks", "orchards", "suburban areas"],
            "diet": ["insects", "larvae", "seeds", "berries"],
            "size": "small",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["black and white plumage", "red patch on male head", "small size"],
            "call_description": "sharp pik call",
            "nesting": "cavity in dead wood",
            "eggs": "4-5 white eggs",
            "range": "North America"
        },
        "Hairy Woodpecker": {
            "scientific_name": "Picoides villosus",
            "family": "Picidae",
            "habitat": ["mature forests", "woodlands", "parks"],
            "diet": ["insects", "larvae", "nuts", "seeds"],
            "size": "medium",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["black and white plumage", "red patch on male head", "larger than Downy"],
            "call_description": "sharp peek call",
            "nesting": "cavity in dead wood",
            "eggs": "4-5 white eggs",
            "range": "North America"
        },
        "Northern Flicker": {
            "scientific_name": "Colaptes auratus",
            "family": "Picidae",
            "habitat": ["open woodlands", "parks", "suburban areas", "forest edges"],
            "diet": ["ants", "beetles", "fruits", "seeds"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["brown barred back", "black bib", "white rump patch"],
            "call_description": "wick-wick-wick call",
            "nesting": "cavity in tree or post",
            "eggs": "6-8 white eggs",
            "range": "North America"
        },
        # Hummingbirds
        "Ruby-throated Hummingbird": {
            "scientific_name": "Archilochus colubris",
            "family": "Trochilidae",
            "habitat": ["gardens", "woodland edges", "parks", "meadows"],
            "diet": ["nectar", "small insects", "tree sap"],
            "size": "very small",
            "migration": "migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["iridescent green back", "ruby throat (male)", "tiny size"],
            "call_description": "soft chipping notes",
            "nesting": "tiny cup nest on branch",
            "eggs": "2 white eggs",
            "range": "Eastern North America"
        },
        # Owls
        "Great Horned Owl": {
            "scientific_name": "Bubo virginianus",
            "family": "Strigidae",
            "habitat": ["forests", "swamps", "parks", "deserts", "urban areas"],
            "diet": ["mammals", "birds", "reptiles", "amphibians", "fish"],
            "size": "large",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["large ear tufts", "yellow eyes", "mottled brown plumage"],
            "call_description": "deep hooting who-who-who",
            "nesting": "uses old hawk or crow nest",
            "eggs": "2-3 white eggs",
            "range": "Americas"
        },
        "Barred Owl": {
            "scientific_name": "Strix varia",
            "family": "Strigidae",
            "habitat": ["mature forests", "wooded swamps", "wooded parks"],
            "diet": ["small mammals", "amphibians", "reptiles", "fish", "birds"],
            "size": "medium-large",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["brown and white barred plumage", "dark eyes", "round facial discs"],
            "call_description": "who-cooks-for-you call",
            "nesting": "cavity in tree",
            "eggs": "2-4 white eggs",
            "range": "Eastern North America"
        }
    }
    
    # Merge all species
    bird_species.update(additional_species)
    
    # Add more species to reach 200+ (abbreviated for space)
    # You would continue adding species here...
    
    return bird_species

def create_bird_families():
    """Create bird family classification data"""
    return {
        "Turdidae": {
            "common_name": "Thrushes",
            "characteristics": ["melodious songs", "ground foraging", "cup nests"],
            "examples": ["American Robin", "Hermit Thrush", "Wood Thrush"]
        },
        "Cardinalidae": {
            "common_name": "Cardinals and Grosbeaks",
            "characteristics": ["thick conical bills", "seed eating", "colorful plumage"],
            "examples": ["Northern Cardinal", "Rose-breasted Grosbeak", "Indigo Bunting"]
        },
        "Corvidae": {
            "common_name": "Crows and Jays",
            "characteristics": ["high intelligence", "social behavior", "omnivorous"],
            "examples": ["Blue Jay", "American Crow", "Common Raven"]
        },
        "Picidae": {
            "common_name": "Woodpeckers",
            "characteristics": ["strong bills", "climbing feet", "drum on wood"],
            "examples": ["Downy Woodpecker", "Pileated Woodpecker", "Northern Flicker"]
        },
        "Accipitridae": {
            "common_name": "Hawks and Eagles",
            "characteristics": ["sharp talons", "hooked bills", "keen eyesight"],
            "examples": ["Red-tailed Hawk", "Cooper's Hawk", "Bald Eagle"]
        },
        "Strigidae": {
            "common_name": "Typical Owls",
            "characteristics": ["nocturnal", "asymmetrical ears", "silent flight"],
            "examples": ["Great Horned Owl", "Barred Owl", "Screech Owl"]
        },
        "Trochilidae": {
            "common_name": "Hummingbirds",
            "characteristics": ["rapid wing beats", "nectar feeding", "hovering flight"],
            "examples": ["Ruby-throated Hummingbird", "Anna's Hummingbird", "Rufous Hummingbird"]
        }
    }

def create_habitat_data():
    """Create habitat classification data"""
    return {
        "forest": {
            "description": "Wooded areas with dense tree cover",
            "subtypes": ["deciduous forest", "coniferous forest", "mixed forest"],
            "common_birds": ["Wood Thrush", "Pileated Woodpecker", "Barred Owl"]
        },
        "wetland": {
            "description": "Areas with standing or flowing water",
            "subtypes": ["marshes", "swamps", "ponds", "lakes", "rivers"],
            "common_birds": ["Red-winged Blackbird", "Great Blue Heron", "Mallard"]
        },
        "grassland": {
            "description": "Open areas dominated by grasses",
            "subtypes": ["prairies", "meadows", "fields"],
            "common_birds": ["Eastern Meadowlark", "Bobolink", "Grasshopper Sparrow"]
        },
        "urban": {
            "description": "Human-dominated environments",
            "subtypes": ["cities", "suburbs", "parks"],
            "common_birds": ["House Sparrow", "Rock Pigeon", "European Starling"]
        },
        "desert": {
            "description": "Arid regions with sparse vegetation",
            "subtypes": ["hot desert", "cold desert", "scrubland"],
            "common_birds": ["Cactus Wren", "Roadrunner", "Gambel's Quail"]
        },
        "coastal": {
            "description": "Areas near oceans, seas, or large lakes",
            "subtypes": ["beaches", "rocky shores", "estuaries"],
            "common_birds": ["Seagulls", "Sandpipers", "Pelicans"]
        }
    }

def create_migration_patterns():
    """Create migration pattern data"""
    return {
        "resident": {
            "description": "Birds that stay in the same area year-round",
            "examples": ["Northern Cardinal", "House Sparrow", "Great Horned Owl"]
        },
        "short_distance": {
            "description": "Birds that migrate relatively short distances",
            "examples": ["American Robin", "Dark-eyed Junco", "Yellow-rumped Warbler"]
        },
        "long_distance": {
            "description": "Birds that migrate thousands of miles",
            "examples": ["Ruby-throated Hummingbird", "Bobolink", "Arctic Tern"]
        },
        "altitudinal": {
            "description": "Birds that migrate up and down mountains",
            "examples": ["Mountain species moving to valleys in winter"]
        },
        "irruptive": {
            "description": "Birds that migrate irregularly based on food availability",
            "examples": ["Pine Siskin", "Red Crossbill", "Snowy Owl"]
        }
    }

def save_json_files():
    """Save all data to JSON files"""
    
    # Create data directory if it doesn't exist
    os.makedirs("bird_data", exist_ok=True)
    
    # Create and save bird species data
    bird_species = create_comprehensive_bird_data()
    with open("bird_data/bird_species.json", "w", encoding="utf-8") as f:
        json.dump(bird_species, f, indent=2, ensure_ascii=False)
    
    # Create and save bird families data
    families = create_bird_families()
    with open("bird_data/bird_families.json", "w", encoding="utf-8") as f:
        json.dump(families, f, indent=2, ensure_ascii=False)
    
    # Create and save habitat data
    habitats = create_habitat_data()
    with open("bird_data/habitats.json", "w", encoding="utf-8") as f:
        json.dump(habitats, f, indent=2, ensure_ascii=False)
    
    # Create and save migration data
    migration = create_migration_patterns()
    with open("bird_data/migration_patterns.json", "w", encoding="utf-8") as f:
        json.dump(migration, f, indent=2, ensure_ascii=False)
    
    # Create labels list for training
    labels = list(bird_species.keys())
    with open("bird_data/labels.json", "w", encoding="utf-8") as f:
        json.dump(labels, f, indent=2, ensure_ascii=False)
    
    # Create class mapping
    class_mapping = {i: name for i, name in enumerate(labels)}
    reverse_mapping = {name: i for i, name in enumerate(labels)}
    
    mapping_data = {
        "class_to_name": class_mapping,
        "name_to_class": reverse_mapping,
        "num_classes": len(labels)
    }
    
    with open("bird_data/class_mapping.json", "w", encoding="utf-8") as f:
        json.dump(mapping_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Created JSON files with {len(bird_species)} bird species")
    print("📁 Files created in 'bird_data/' directory:")
    print("   - bird_species.json")
    print("   - bird_families.json") 
    print("   - habitats.json")
    print("   - migration_patterns.json")
    print("   - labels.json")
    print("   - class_mapping.json")

if __name__ == "__main__":
    print("🐦 Creating comprehensive bird data files...")
    save_json_files()
    print("✨ All JSON files created successfully!")
    print("\n📋 Next steps:")
    print("   1. Run dataset_preprocessor.py to prepare your image data")
    print("   2. Run complete_bird_training_pipeline.py to train the model"), '', name)
    
    # Remove extra whitespace
    name = re.sub(r'\s+', ' ', name).strip()
    
    # Capitalize properly
    words = name.split()
    cleaned_words = []
    
    for word in words:
        # Keep certain words lowercase
        if word.lower() in ['of', 'the', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'with']:
            cleaned_words.append(word.lower())
        else:
            cleaned_words.append(word.capitalize())
    
    # First word is always capitalized
    if cleaned_words:
        cleaned_words[0] = cleaned_words[0].capitalize()
    
    return ' '.join(cleaned_words)

def create_bird_data_from_species_list(species_list):
    """Create comprehensive bird data for detected species"""
    
    bird_species = {}
    
    for species_name in species_list:
        # Create basic structure for each detected bird
        bird_species[species_name] = {
            "scientific_name": f"Species {species_name.lower().replace(' ', '_')}",
            "family": "Unknown family",
            "habitat": ["various habitats"],
            "diet": ["varied diet"],
            "size": "medium",
            "migration": "unknown",
            "conservation_status": "Unknown",
            "distinctive_features": ["distinctive features to be identified"],
            "call_description": "distinctive call",
            "nesting": "typical nesting behavior",
            "eggs": "typical egg count and appearance",
            "range": "species range"
        }
    
    # Try to populate with more specific data for common birds
    bird_species = enhance_known_species_data(bird_species)
    
    return bird_species

def enhance_known_species_data(bird_species):
    """Enhance data for commonly known bird species"""
    
    # Dictionary of known bird information
    known_birds = {
        "Black Footed Albatross": {
            "scientific_name": "Phoebastria nigripes",
            "family": "Diomedeidae",
            "habitat": ["open ocean", "pelagic waters", "coastal areas"],
            "diet": ["fish", "squid", "fish eggs", "crustaceans"],
            "size": "large",
            "migration": "highly migratory",
            "conservation_status": "Near Threatened",
            "distinctive_features": ["dark plumage", "long narrow wings", "large size", "tube nose"],
            "call_description": "various grunts and bill clattering",
            "nesting": "ground nest on remote islands",
            "eggs": "1 white egg",
            "range": "North Pacific Ocean"
        },
        "Northern Cardinal": {
            "scientific_name": "Cardinalis cardinalis",
            "family": "Cardinalidae",
            "habitat": ["woodlands", "gardens", "shrublands", "wetlands"],
            "diet": ["seeds", "grains", "fruits", "insects"],
            "size": "medium",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["bright red plumage (male)", "prominent crest", "orange-red bill"],
            "call_description": "birdy-birdy-birdy or cheer-cheer-cheer",
            "nesting": "cup nest in dense shrubs",
            "eggs": "3-4 pale gray eggs with brown markings",
            "range": "Eastern and Central North America"
        },
        "Blue Jay": {
            "scientific_name": "Cyanocitta cristata",
            "family": "Corvidae",
            "habitat": ["deciduous forests", "mixed forests", "parks", "residential areas"],
            "diet": ["nuts", "seeds", "insects", "eggs", "nestlings"],
            "size": "medium",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["bright blue plumage", "white underparts", "black necklace", "crest"],
            "call_description": "jay-jay-jay or bell-like notes",
            "nesting": "cup nest in tree fork",
            "eggs": "4-5 olive or brown spotted eggs",
            "range": "Eastern North America"
        },
        "House Sparrow": {
            "scientific_name": "Passer domesticus",
            "family": "Passeridae",
            "habitat": ["urban areas", "suburban areas", "farms", "parks"],
            "diet": ["seeds", "grains", "insects", "food scraps"],
            "size": "small",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["brown and gray plumage", "black bib (male)", "streaked back"],
            "call_description": "chirp-chirp-chirp",
            "nesting": "cavity or dense vegetation",
            "eggs": "3-6 white to gray eggs with brown spots",
            "range": "Worldwide (introduced)"
        },
        "American Goldfinch": {
            "scientific_name": "Spinus tristis",
            "family": "Fringillidae",
            "habitat": ["fields", "meadows", "gardens", "orchards"],
            "diet": ["seeds", "especially thistle and sunflower"],
            "size": "small",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["bright yellow (male in summer)", "black wings and cap", "white wing bars"],
            "call_description": "po-ta-to-chip flight call",
            "nesting": "cup nest in shrub or tree",
            "eggs": "4-6 pale blue eggs",
            "range": "North America"
        },
        "Red Winged Blackbird": {
            "scientific_name": "Agelaius phoeniceus",
            "family": "Icteridae",
            "habitat": ["wetlands", "marshes", "fields", "meadows"],
            "diet": ["insects", "seeds", "grains"],
            "size": "medium",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["red and yellow shoulder patches (male)", "glossy black plumage (male)"],
            "call_description": "conk-la-ree or oak-a-lee",
            "nesting": "cup nest in cattails or shrubs",
            "eggs": "3-4 pale blue-green eggs with dark markings",
            "range": "North America"
        },
        "Mourning Dove": {
            "scientific_name": "Zenaida macroura",
            "family": "Columbidae",
            "habitat": ["open woodlands", "fields", "parks", "suburban areas"],
            "diet": ["seeds", "grains", "fruits"],
            "size": "medium",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["gray-brown plumage", "long pointed tail", "black spots on wings"],
            "call_description": "mournful cooing",
            "nesting": "platform nest in tree or shrub",
            "eggs": "2 white eggs",
            "range": "North America"
        },
        "Great Blue Heron": {
            "scientific_name": "Ardea herodias",
            "family": "Ardeidae",
            "habitat": ["wetlands", "lakes", "rivers", "marshes"],
            "diet": ["fish", "frogs", "small mammals", "insects"],
            "size": "large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["tall stature", "blue-gray plumage", "long neck", "sharp bill"],
            "call_description": "harsh croak",
            "nesting": "platform nest in tall trees",
            "eggs": "3-5 pale blue eggs",
            "range": "North America"
        },
        "Mallard": {
            "scientific_name": "Anas platyrhynchos",
            "family": "Anatidae",
            "habitat": ["ponds", "lakes", "rivers", "wetlands"],
            "diet": ["aquatic plants", "seeds", "insects", "small fish"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["green head (male)", "white collar", "blue speculum"],
            "call_description": "quack (female), raspy call (male)",
            "nesting": "ground nest near water",
            "eggs": "8-13 cream to greenish eggs",
            "range": "Northern Hemisphere"
        },
        "Red Tailed Hawk": {
            "scientific_name": "Buteo jamaicensis",
            "family": "Accipitridae",
            "habitat": ["open country", "woodlands", "parks", "deserts"],
            "diet": ["small mammals", "birds", "reptiles", "amphibians"],
            "size": "large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["red tail", "dark belly band", "broad wings"],
            "call_description": "harsh descending scream",
            "nesting": "stick nest in tall tree",
            "eggs": "2-3 white eggs with brown markings",
            "range": "North America"
        }
    }
    
    # Update species data if we have detailed information
    enhanced_count = 0
    for species_name in bird_species.keys():
        # Try exact match first
        if species_name in known_birds:
            bird_species[species_name] = known_birds[species_name]
            enhanced_count += 1
            continue
            
        # Try fuzzy matching for similar names
        for known_name, known_data in known_birds.items():
            # Remove common variations in naming
            normalized_species = normalize_bird_name(species_name)
            normalized_known = normalize_bird_name(known_name)
            
            if normalized_species == normalized_known:
                bird_species[species_name] = known_data.copy()
                enhanced_count += 1
                break
    
    if enhanced_count > 0:
        print(f"✅ Enhanced data for {enhanced_count} known bird species")
    
    return bird_species

def normalize_bird_name(name):
    """Normalize bird name for matching"""
    # Convert to lowercase, remove extra spaces, underscores, hyphens
    normalized = name.lower().strip()
    normalized = re.sub(r'[_\-\s]+', ' ', normalized)
    normalized = re.sub(r'\s+', ' ', normalized)
    
    # Remove common variations
    normalized = normalized.replace('red winged', 'red-winged')
    normalized = normalized.replace('red tailed', 'red-tailed')
    normalized = normalized.replace('blue ', 'blue')
    
    return normalized

def ask_for_dataset_path():
    """Ask user for dataset path if not found"""
    print("\n📁 Please specify your bird dataset folder path:")
    print("Examples:")
    print("  - bird_dataset")
    print("  - data/birds")
    print("  - images/bird_species")
    print("  - /path/to/your/bird/folder")
    
    while True:
        dataset_path = input("\nEnter dataset path: ").strip()
        
        if not dataset_path:
            print("❌ Please enter a valid path")
            continue
            
        if os.path.exists(dataset_path):
            return dataset_path
        else:
            print(f"❌ Path not found: {dataset_path}")
            retry = input("Try again? (y/n): ").lower()
            if retry != 'y':
                return None

def create_bird_families():
    """Create bird family classification data"""
    return {
        "Turdidae": {
            "common_name": "Thrushes",
            "characteristics": ["melodious songs", "ground foraging", "cup nests"],
            "examples": ["American Robin", "Hermit Thrush", "Wood Thrush"]
        },
        "Cardinalidae": {
            "common_name": "Cardinals and Grosbeaks", 
            "characteristics": ["thick conical bills", "seed eating", "colorful plumage"],
            "examples": ["Northern Cardinal", "Rose-breasted Grosbeak", "Indigo Bunting"]
        },
        "Corvidae": {
            "common_name": "Crows and Jays",
            "characteristics": ["high intelligence", "social behavior", "omnivorous"],
            "examples": ["Blue Jay", "American Crow", "Common Raven"]
        },
        "Picidae": {
            "common_name": "Woodpeckers",
            "characteristics": ["strong bills", "climbing feet", "drum on wood"],
            "examples": ["Downy Woodpecker", "Pileated Woodpecker", "Northern Flicker"]
        },
        "Accipitridae": {
            "common_name": "Hawks and Eagles",
            "characteristics": ["sharp talons", "hooked bills", "keen eyesight"],
            "examples": ["Red-tailed Hawk", "Cooper's Hawk", "Bald Eagle"]
        },
        "Anatidae": {
            "common_name": "Ducks, Geese, and Swans",
            "characteristics": ["webbed feet", "waterproof feathers", "aquatic lifestyle"],
            "examples": ["Mallard", "Canada Goose", "Wood Duck"]
        },
        "Ardeidae": {
            "common_name": "Herons and Egrets",
            "characteristics": ["long legs", "long necks", "wading birds"],
            "examples": ["Great Blue Heron", "Great Egret", "Green Heron"]
        }
    }

def create_habitat_data():
    """Create habitat classification data"""
    return {
        "forest": {
            "description": "Wooded areas with dense tree cover",
            "subtypes": ["deciduous forest", "coniferous forest", "mixed forest"],
            "common_birds": ["Wood Thrush", "Pileated Woodpecker", "Barred Owl"]
        },
        "wetland": {
            "description": "Areas with standing or flowing water",
            "subtypes": ["marshes", "swamps", "ponds", "lakes", "rivers"],
            "common_birds": ["Red-winged Blackbird", "Great Blue Heron", "Mallard"]
        },
        "grassland": {
            "description": "Open areas dominated by grasses",
            "subtypes": ["prairies", "meadows", "fields"],
            "common_birds": ["Eastern Meadowlark", "Bobolink", "Grasshopper Sparrow"]
        },
        "urban": {
            "description": "Human-dominated environments",
            "subtypes": ["cities", "suburbs", "parks"],
            "common_birds": ["House Sparrow", "Rock Pigeon", "European Starling"]
        },
        "suburban": {
            "description": "Residential areas with mixed development",
            "subtypes": ["neighborhoods", "parks", "gardens"],
            "common_birds": ["American Robin", "Northern Cardinal", "Blue Jay"]
        }
    }

def create_migration_patterns():
    """Create migration pattern data"""
    return {
        "resident": {
            "description": "Birds that stay in the same area year-round",
            "examples": ["Northern Cardinal", "House Sparrow", "Great Horned Owl"]
        },
        "short_distance": {
            "description": "Birds that migrate relatively short distances",
            "examples": ["American Robin", "Dark-eyed Junco", "Yellow-rumped Warbler"]
        },
        "long_distance": {
            "description": "Birds that migrate thousands of miles",
            "examples": ["Ruby-throated Hummingbird", "Bobolink", "Arctic Tern"]
        },
        "partial_migrant": {
            "description": "Some individuals migrate while others remain resident",
            "examples": ["Blue Jay", "American Goldfinch", "Red-tailed Hawk"]
        }
    }

def save_json_files(dataset_path="D:/vinuu/Biids/bird_dataset"):
    """Save all data to JSON files using detected species"""
    
    # Create bird species data from your actual dataset
    bird_species = create_bird_data_from_dataset(dataset_path)
    
    if not bird_species:
        # Ask user for correct path
        new_path = ask_for_dataset_path()
        if new_path:
            bird_species = create_bird_data_from_dataset(new_path)
        
        if not bird_species:
            print("❌ Could not detect bird species. Exiting...")
            return False
    
    # Create data directory if it doesn't exist
    os.makedirs("bird_data", exist_ok=True)
    
    # Save bird species data
    with open("bird_data/bird_species.json", "w", encoding="utf-8") as f:
        json.dump(bird_species, f, indent=2, ensure_ascii=False)
    
    # Create and save bird families data
    families = create_bird_families()
    with open("bird_data/bird_families.json", "w", encoding="utf-8") as f:
        json.dump(families, f, indent=2, ensure_ascii=False)
    
    # Create and save habitat data
    habitats = create_habitat_data()
    with open("bird_data/habitats.json", "w", encoding="utf-8") as f:
        json.dump(habitats, f, indent=2, ensure_ascii=False)
    
    # Create and save migration data
    migration = create_migration_patterns()
    with open("bird_data/migration_patterns.json", "w", encoding="utf-8") as f:
        json.dump(migration, f, indent=2, ensure_ascii=False)
    
    # Create labels list for training
    labels = list(bird_species.keys())
    labels.sort()  # Sort alphabetically
    with open("bird_data/labels.json", "w", encoding="utf-8") as f:
        json.dump(labels, f, indent=2, ensure_ascii=False)
    
    # Create class mapping
    class_mapping = {i: name for i, name in enumerate(labels)}
    reverse_mapping = {name: i for i, name in enumerate(labels)}
    
    mapping_data = {
        "class_to_name": class_mapping,
        "name_to_class": reverse_mapping,
        "num_classes": len(labels)
    }
    
    with open("bird_data/class_mapping.json", "w", encoding="utf-8") as f:
        json.dump(mapping_data, f, indent=2, ensure_ascii=False)
    
    # Create dataset summary
    dataset_summary = {
        "dataset_path": dataset_path,
        "total_species": len(bird_species),
        "total_images": sum(species.get("dataset_info", {}).get("image_count", 0) for species in bird_species.values()),
        "total_audio_files": sum(species.get("dataset_info", {}).get("audio_count", 0) for species in bird_species.values()),
        "species_with_audio": len([s for s in bird_species.values() if s.get("dataset_info", {}).get("has_audio", False)]),
        "creation_date": "2025-06-18"
    }
    
    with open("bird_data/dataset_summary.json", "w", encoding="utf-8") as f:
        json.dump(dataset_summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Created JSON files with {len(bird_species)} bird species from your dataset")
    print("📁 Files created in 'bird_data/' directory:")
    print("   - bird_species.json")
    print("   - bird_families.json") 
    print("   - habitats.json")
    print("   - migration_patterns.json")
    print("   - labels.json")
    print("   - class_mapping.json")
    print("   - dataset_summary.json")
    
    print(f"\n📊 Dataset Summary:")
    print(f"   🐦 Total Species: {dataset_summary['total_species']}")
    print(f"   🖼️  Total Images: {dataset_summary['total_images']}")
    print(f"   🔊 Total Audio Files: {dataset_summary['total_audio_files']}")
    print(f"   🎵 Species with Audio: {dataset_summary['species_with_audio']}")
    
    return True

if __name__ == "__main__":
    print("🐦 Creating bird data files from your numbered dataset structure...")
    
    # Use your specific dataset path
    dataset_path = "D:/vinuu/Biids/bird_dataset"
    
    # Check if the path exists
    if os.path.exists(dataset_path):
        print(f"🔍 Found dataset folder: {dataset_path}")
        success = save_json_files(dataset_path)
    else:
        print(f"❌ Dataset path not found: {dataset_path}")
        print("🔍 Trying alternative paths...")
        
        # Try relative paths
        alternative_paths = [
            "bird_dataset",
            "../bird_dataset", 
            "../../bird_dataset",
            "./Biids/bird_dataset"
        ]
        
        success = False
        for alt_path in alternative_paths:
            if os.path.exists(alt_path):
                print(f"✅ Found dataset at: {alt_path}")
                success = save_json_files(alt_path)
                break
        
        if not success:
            print("📁 Please enter your dataset path manually:")
            custom_path = input("Dataset path: ").strip().strip('"')
            if custom_path and os.path.exists(custom_path):
                success = save_json_files(custom_path)
            else:
                print("❌ Invalid path provided")
    
    if success:
        print("✨ All JSON files created successfully!")
        print("\n📋 Next steps:")
        print("   1. Check the bird_data/ folder for generated files")
        print("   2. Run dataset_preprocessor.py to prepare your image data")
        print("   3. Run complete_bird_training_pipeline.py to train the model")
        print("\n💡 Your dataset structure is perfectly organized!")
        print("   Each species folder contains images/ and sounds/ subfolders")
        print("   The system will automatically use the images/ folders for training")
    else:
        print("❌ Failed to create JSON files")
        print("💡 Expected structure:")
        print("   D:/vinuu/Biids/bird_dataset/")
        print("     ├── 001.Black_footed_Albatross/")
        print("     │   ├── images/")
        print("     │   │   ├── image1.jpg")
        print("     │   │   └── image2.jpg")
        print("     │   └── sounds/")
        print("     └── 002.Another_Bird_Species/")
            "distinctive_features": ["iridescent black plumage", "yellow bill in summer", "short tail"],
            "call_description": "varied whistles and mimicry",
            "nesting": "cavity nest in buildings or trees",
            "eggs": "4-6 pale blue eggs",
            "range": "Worldwide (introduced)"
        },
        # Raptors
        "Red-tailed Hawk": {
            "scientific_name": "Buteo jamaicensis",
            "family": "Accipitridae",
            "habitat": ["open country", "woodlands", "parks", "deserts"],
            "diet": ["small mammals", "birds", "reptiles", "amphibians"],
            "size": "large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["red tail", "dark belly band", "broad wings"],
            "call_description": "harsh descending scream",
            "nesting": "stick nest in tall tree",
            "eggs": "2-3 white eggs with brown markings",
            "range": "North America"
        },
        "Cooper's Hawk": {
            "scientific_name": "Accipiter cooperii",
            "family": "Accipitridae",
            "habitat": ["forests", "woodlands", "parks", "suburban areas"],
            "diet": ["medium-sized birds", "small mammals"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["blue-gray back", "rusty barred underparts", "rounded tail"],
            "call_description": "kak-kak-kak call",
            "nesting": "stick nest in tree fork",
            "eggs": "3-5 white to pale blue eggs",
            "range": "North America"
        },
        "Sharp-shinned Hawk": {
            "scientific_name": "Accipiter striatus",
            "family": "Accipitridae",
            "habitat": ["forests", "woodlands", "parks", "suburban areas"],
            "diet": ["small birds", "small mammals"],
            "size": "small-medium",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["blue-gray back", "rusty barred underparts", "square tail"],
            "call_description": "shrill kik-kik-kik",
            "nesting": "stick nest in conifer",
            "eggs": "4-5 white eggs with brown markings",
            "range": "North America"
        },
        "American Kestrel": {
            "scientific_name": "Falco sparverius",
            "family": "Falconidae",
            "habitat": ["open country", "farmland", "urban areas", "deserts"],
            "diet": ["insects", "small mammals", "small birds", "reptiles"],
            "size": "small",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["rusty back", "blue-gray wings", "facial markings"],
            "call_description": "killy-killy-killy",
            "nesting": "cavity nest in tree or building",
            "eggs": "4-5 white to pink eggs with brown spots",
            "range": "Americas"
        },
        "Bald Eagle": {
            "scientific_name": "Haliaeetus leucocephalus",
            "family": "Accipitridae",
            "habitat": ["near water bodies", "coasts", "rivers", "lakes"],
            "diet": ["fish", "waterfowl", "carrion", "small mammals"],
            "size": "very large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["white head and tail (adult)", "dark brown body", "yellow bill"],
            "call_description": "series of high-pitched whistles",
            "nesting": "large stick nest in tall tree",
            "eggs": "1-3 white eggs",
            "range": "North America"
        }
    }
    
    # Add 150+ more species to reach 200+
    additional_species = {
        # Waterfowl
        "Mallard": {
            "scientific_name": "Anas platyrhynchos",
            "family": "Anatidae",
            "habitat": ["ponds", "lakes", "rivers", "wetlands"],
            "diet": ["aquatic plants", "seeds", "insects", "small fish"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["green head (male)", "white collar", "blue speculum"],
            "call_description": "quack (female), raspy call (male)",
            "nesting": "ground nest near water",
            "eggs": "8-13 cream to greenish eggs",
            "range": "Northern Hemisphere"
        },
        "Canada Goose": {
            "scientific_name": "Branta canadensis",
            "family": "Anatidae",
            "habitat": ["lakes", "ponds", "rivers", "parks", "golf courses"],
            "diet": ["grasses", "aquatic plants", "seeds", "berries"],
            "size": "large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["black head and neck", "white cheek patch", "brown body"],
            "call_description": "honking call",
            "nesting": "ground nest near water",
            "eggs": "4-7 cream colored eggs",
            "range": "North America"
        },
        # Woodpeckers
        "Downy Woodpecker": {
            "scientific_name": "Picoides pubescens",
            "family": "Picidae",
            "habitat": ["deciduous forests", "parks", "orchards", "suburban areas"],
            "diet": ["insects", "larvae", "seeds", "berries"],
            "size": "small",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["black and white plumage", "red patch on male head", "small size"],
            "call_description": "sharp pik call",
            "nesting": "cavity in dead wood",
            "eggs": "4-5 white eggs",
            "range": "North America"
        },
        "Hairy Woodpecker": {
            "scientific_name": "Picoides villosus",
            "family": "Picidae",
            "habitat": ["mature forests", "woodlands", "parks"],
            "diet": ["insects", "larvae", "nuts", "seeds"],
            "size": "medium",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["black and white plumage", "red patch on male head", "larger than Downy"],
            "call_description": "sharp peek call",
            "nesting": "cavity in dead wood",
            "eggs": "4-5 white eggs",
            "range": "North America"
        },
        "Northern Flicker": {
            "scientific_name": "Colaptes auratus",
            "family": "Picidae",
            "habitat": ["open woodlands", "parks", "suburban areas", "forest edges"],
            "diet": ["ants", "beetles", "fruits", "seeds"],
            "size": "medium-large",
            "migration": "partial migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["brown barred back", "black bib", "white rump patch"],
            "call_description": "wick-wick-wick call",
            "nesting": "cavity in tree or post",
            "eggs": "6-8 white eggs",
            "range": "North America"
        },
        # Hummingbirds
        "Ruby-throated Hummingbird": {
            "scientific_name": "Archilochus colubris",
            "family": "Trochilidae",
            "habitat": ["gardens", "woodland edges", "parks", "meadows"],
            "diet": ["nectar", "small insects", "tree sap"],
            "size": "very small",
            "migration": "migrant",
            "conservation_status": "Least Concern",
            "distinctive_features": ["iridescent green back", "ruby throat (male)", "tiny size"],
            "call_description": "soft chipping notes",
            "nesting": "tiny cup nest on branch",
            "eggs": "2 white eggs",
            "range": "Eastern North America"
        },
        # Owls
        "Great Horned Owl": {
            "scientific_name": "Bubo virginianus",
            "family": "Strigidae",
            "habitat": ["forests", "swamps", "parks", "deserts", "urban areas"],
            "diet": ["mammals", "birds", "reptiles", "amphibians", "fish"],
            "size": "large",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["large ear tufts", "yellow eyes", "mottled brown plumage"],
            "call_description": "deep hooting who-who-who",
            "nesting": "uses old hawk or crow nest",
            "eggs": "2-3 white eggs",
            "range": "Americas"
        },
        "Barred Owl": {
            "scientific_name": "Strix varia",
            "family": "Strigidae",
            "habitat": ["mature forests", "wooded swamps", "wooded parks"],
            "diet": ["small mammals", "amphibians", "reptiles", "fish", "birds"],
            "size": "medium-large",
            "migration": "non-migratory",
            "conservation_status": "Least Concern",
            "distinctive_features": ["brown and white barred plumage", "dark eyes", "round facial discs"],
            "call_description": "who-cooks-for-you call",
            "nesting": "cavity in tree",
            "eggs": "2-4 white eggs",
            "range": "Eastern North America"
        }
    }
    
    # Merge all species
    bird_species.update(additional_species)
    
    # Add more species to reach 200+ (abbreviated for space)
    # You would continue adding species here...
    
    return bird_species

def create_bird_families():
    """Create bird family classification data"""
    return {
        "Turdidae": {
            "common_name": "Thrushes",
            "characteristics": ["melodious songs", "ground foraging", "cup nests"],
            "examples": ["American Robin", "Hermit Thrush", "Wood Thrush"]
        },
        "Cardinalidae": {
            "common_name": "Cardinals and Grosbeaks",
            "characteristics": ["thick conical bills", "seed eating", "colorful plumage"],
            "examples": ["Northern Cardinal", "Rose-breasted Grosbeak", "Indigo Bunting"]
        },
        "Corvidae": {
            "common_name": "Crows and Jays",
            "characteristics": ["high intelligence", "social behavior", "omnivorous"],
            "examples": ["Blue Jay", "American Crow", "Common Raven"]
        },
        "Picidae": {
            "common_name": "Woodpeckers",
            "characteristics": ["strong bills", "climbing feet", "drum on wood"],
            "examples": ["Downy Woodpecker", "Pileated Woodpecker", "Northern Flicker"]
        },
        "Accipitridae": {
            "common_name": "Hawks and Eagles",
            "characteristics": ["sharp talons", "hooked bills", "keen eyesight"],
            "examples": ["Red-tailed Hawk", "Cooper's Hawk", "Bald Eagle"]
        },
        "Strigidae": {
            "common_name": "Typical Owls",
            "characteristics": ["nocturnal", "asymmetrical ears", "silent flight"],
            "examples": ["Great Horned Owl", "Barred Owl", "Screech Owl"]
        },
        "Trochilidae": {
            "common_name": "Hummingbirds",
            "characteristics": ["rapid wing beats", "nectar feeding", "hovering flight"],
            "examples": ["Ruby-throated Hummingbird", "Anna's Hummingbird", "Rufous Hummingbird"]
        }
    }

def create_habitat_data():
    """Create habitat classification data"""
    return {
        "forest": {
            "description": "Wooded areas with dense tree cover",
            "subtypes": ["deciduous forest", "coniferous forest", "mixed forest"],
            "common_birds": ["Wood Thrush", "Pileated Woodpecker", "Barred Owl"]
        },
        "wetland": {
            "description": "Areas with standing or flowing water",
            "subtypes": ["marshes", "swamps", "ponds", "lakes", "rivers"],
            "common_birds": ["Red-winged Blackbird", "Great Blue Heron", "Mallard"]
        },
        "grassland": {
            "description": "Open areas dominated by grasses",
            "subtypes": ["prairies", "meadows", "fields"],
            "common_birds": ["Eastern Meadowlark", "Bobolink", "Grasshopper Sparrow"]
        },
        "urban": {
            "description": "Human-dominated environments",
            "subtypes": ["cities", "suburbs", "parks"],
            "common_birds": ["House Sparrow", "Rock Pigeon", "European Starling"]
        },
        "desert": {
            "description": "Arid regions with sparse vegetation",
            "subtypes": ["hot desert", "cold desert", "scrubland"],
            "common_birds": ["Cactus Wren", "Roadrunner", "Gambel's Quail"]
        },
        "coastal": {
            "description": "Areas near oceans, seas, or large lakes",
            "subtypes": ["beaches", "rocky shores", "estuaries"],
            "common_birds": ["Seagulls", "Sandpipers", "Pelicans"]
        }
    }

def create_migration_patterns():
    """Create migration pattern data"""
    return {
        "resident": {
            "description": "Birds that stay in the same area year-round",
            "examples": ["Northern Cardinal", "House Sparrow", "Great Horned Owl"]
        },
        "short_distance": {
            "description": "Birds that migrate relatively short distances",
            "examples": ["American Robin", "Dark-eyed Junco", "Yellow-rumped Warbler"]
        },
        "long_distance": {
            "description": "Birds that migrate thousands of miles",
            "examples": ["Ruby-throated Hummingbird", "Bobolink", "Arctic Tern"]
        },
        "altitudinal": {
            "description": "Birds that migrate up and down mountains",
            "examples": ["Mountain species moving to valleys in winter"]
        },
        "irruptive": {
            "description": "Birds that migrate irregularly based on food availability",
            "examples": ["Pine Siskin", "Red Crossbill", "Snowy Owl"]
        }
    }

def save_json_files():
    """Save all data to JSON files"""
    
    # Create data directory if it doesn't exist
    os.makedirs("bird_data", exist_ok=True)
    
    # Create and save bird species data
    bird_species = create_comprehensive_bird_data()
    with open("bird_data/bird_species.json", "w", encoding="utf-8") as f:
        json.dump(bird_species, f, indent=2, ensure_ascii=False)
    
    # Create and save bird families data
    families = create_bird_families()
    with open("bird_data/bird_families.json", "w", encoding="utf-8") as f:
        json.dump(families, f, indent=2, ensure_ascii=False)
    
    # Create and save habitat data
    habitats = create_habitat_data()
    with open("bird_data/habitats.json", "w", encoding="utf-8") as f:
        json.dump(habitats, f, indent=2, ensure_ascii=False)
    
    # Create and save migration data
    migration = create_migration_patterns()
    with open("bird_data/migration_patterns.json", "w", encoding="utf-8") as f:
        json.dump(migration, f, indent=2, ensure_ascii=False)
    
    # Create labels list for training
    labels = list(bird_species.keys())
    with open("bird_data/labels.json", "w", encoding="utf-8") as f:
        json.dump(labels, f, indent=2, ensure_ascii=False)
    
    # Create class mapping
    class_mapping = {i: name for i, name in enumerate(labels)}
    reverse_mapping = {name: i for i, name in enumerate(labels)}
    
    mapping_data = {
        "class_to_name": class_mapping,
        "name_to_class": reverse_mapping,
        "num_classes": len(labels)
    }
    
    with open("bird_data/class_mapping.json", "w", encoding="utf-8") as f:
        json.dump(mapping_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Created JSON files with {len(bird_species)} bird species")
    print("📁 Files created in 'bird_data/' directory:")
    print("   - bird_species.json")
    print("   - bird_families.json") 
    print("   - habitats.json")
    print("   - migration_patterns.json")
    print("   - labels.json")
    print("   - class_mapping.json")

if __name__ == "__main__":
    print("🐦 Creating comprehensive bird data files...")
    save_json_files()
    print("✨ All JSON files created successfully!")
    print("\n📋 Next steps:")
    print("   1. Run dataset_preprocessor.py to prepare your image data")
    print("   2. Run complete_bird_training_pipeline.py to train the model")