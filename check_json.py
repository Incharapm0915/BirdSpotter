import json

# Read the bird_species.json file
try:
    with open('D:/vinuu/Biids/app/assets/data/bird_species.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"✅ File loaded successfully!")
    print(f"📊 Total species: {len(data)}")
    print(f"\n🔑 First 10 keys in JSON:")
    
    for i, key in enumerate(list(data.keys())[:10]):
        print(f"  {i+1}. \"{key}\"")
    
    print(f"\n🔍 Checking specific birds:")
    
    # Check if these birds exist
    test_birds = [
        "Black footed Albatross",
        "Mockingbird",
        "001.Black_footed_Albatross",
        "091.Mockingbird"
    ]
    
    for bird in test_birds:
        if bird in data:
            print(f"  ✅ Found: \"{bird}\"")
            print(f"     Scientific name: {data[bird].get('scientific_name', 'N/A')}")
        else:
            print(f"  ❌ NOT found: \"{bird}\"")
    
    print(f"\n📝 Sample data structure for first bird:")
    first_key = list(data.keys())[0]
    print(f"Key: \"{first_key}\"")
    print(json.dumps(data[first_key], indent=2)[:500])
    
except FileNotFoundError:
    print("❌ File not found at: D:/vinuu/Biids/app/assets/data/bird_species.json")
    print("\nPlease check if:")
    print("1. The file exists")
    print("2. The path is correct")
except json.JSONDecodeError as e:
    print(f"❌ JSON parsing error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")