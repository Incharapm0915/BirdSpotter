"""
Audio Data Augmentation Script
Expands limited bird audio datasets through augmentation techniques
Use when you have <10 recordings per species
"""

import os
import librosa
import soundfile as sf
import numpy as np
from pathlib import Path
import json

# Configuration
BASE_DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
MIN_RECORDINGS = 10  # Augment species with fewer than this
AUGMENTATION_MULTIPLIER = 5  # Create 5 variations per original

print("=" * 70)
print("🔊 Audio Data Augmentation for Bird Calls")
print("=" * 70)

def time_stretch(audio, rate):
    """Stretch or compress audio in time"""
    return librosa.effects.time_stretch(audio, rate=rate)

def pitch_shift(audio, sr, n_steps):
    """Shift pitch up or down"""
    return librosa.effects.pitch_shift(audio, sr=sr, n_steps=n_steps)

def add_noise(audio, noise_level=0.005):
    """Add white noise to audio"""
    noise = np.random.normal(0, noise_level, audio.shape)
    return audio + noise

def change_volume(audio, factor):
    """Change volume of audio"""
    return audio * factor

def time_shift(audio, shift_max=0.2):
    """Shift audio in time (circular shift)"""
    shift = int(np.random.uniform(-shift_max, shift_max) * len(audio))
    return np.roll(audio, shift)

def augment_audio(audio_path, output_dir, base_filename, sr=22050):
    """Create augmented versions of an audio file"""
    print(f"      🔄 Augmenting: {base_filename}")
    
    # Load audio
    audio, sr = librosa.load(audio_path, sr=sr)
    
    augmented_files = []
    
    # 1. Time Stretch variations
    for i, rate in enumerate([0.9, 1.1], 1):
        aug_audio = time_stretch(audio, rate)
        output_path = os.path.join(output_dir, f"{base_filename}_timestretch{i}.wav")
        sf.write(output_path, aug_audio, sr)
        augmented_files.append(output_path)
        print(f"         ✅ Time stretch {rate}x")
    
    # 2. Pitch Shift variations
    for i, n_steps in enumerate([2, -2], 1):
        aug_audio = pitch_shift(audio, sr, n_steps)
        output_path = os.path.join(output_dir, f"{base_filename}_pitch{i}.wav")
        sf.write(output_path, aug_audio, sr)
        augmented_files.append(output_path)
        print(f"         ✅ Pitch shift {n_steps} steps")
    
    # 3. Noise addition
    aug_audio = add_noise(audio, noise_level=0.003)
    output_path = os.path.join(output_dir, f"{base_filename}_noise.wav")
    sf.write(output_path, aug_audio, sr)
    augmented_files.append(output_path)
    print(f"         ✅ Added noise")
    
    # 4. Volume change
    for i, factor in enumerate([0.8, 1.2], 1):
        aug_audio = change_volume(audio, factor)
        output_path = os.path.join(output_dir, f"{base_filename}_vol{i}.wav")
        sf.write(output_path, aug_audio, sr)
        augmented_files.append(output_path)
        print(f"         ✅ Volume {factor}x")
    
    # 5. Time shift
    aug_audio = time_shift(audio, shift_max=0.1)
    output_path = os.path.join(output_dir, f"{base_filename}_shift.wav")
    sf.write(output_path, aug_audio, sr)
    augmented_files.append(output_path)
    print(f"         ✅ Time shift")
    
    # 6. Combined augmentation (noise + time stretch)
    aug_audio = add_noise(time_stretch(audio, 0.95), noise_level=0.002)
    output_path = os.path.join(output_dir, f"{base_filename}_combo.wav")
    sf.write(output_path, aug_audio, sr)
    augmented_files.append(output_path)
    print(f"         ✅ Combined (noise + stretch)")
    
    return augmented_files

def analyze_dataset():
    """Analyze current dataset and identify species needing augmentation"""
    species_counts = {}
    
    print("\n📊 Analyzing dataset...")
    
    bird_folders = sorted([f for f in os.listdir(BASE_DATA_DIR) 
                          if os.path.isdir(os.path.join(BASE_DATA_DIR, f))])
    
    for bird_folder in bird_folders:
        sounds_dir = os.path.join(BASE_DATA_DIR, bird_folder, "sounds")
        
        if not os.path.exists(sounds_dir):
            species_counts[bird_folder] = 0
            continue
        
        audio_files = [f for f in os.listdir(sounds_dir) 
                       if f.lower().endswith(('.mp3', '.wav', '.ogg', '.flac'))]
        
        species_counts[bird_folder] = len(audio_files)
    
    return species_counts

def main():
    # Analyze dataset
    species_counts = analyze_dataset()
    
    print(f"\n📋 Dataset Status:")
    print(f"   Total species: {len(species_counts)}")
    
    # Identify species needing augmentation
    needs_augmentation = {k: v for k, v in species_counts.items() if v > 0 and v < MIN_RECORDINGS}
    has_enough = {k: v for k, v in species_counts.items() if v >= MIN_RECORDINGS}
    no_audio = {k: v for k, v in species_counts.items() if v == 0}
    
    print(f"   Sufficient audio (≥{MIN_RECORDINGS}): {len(has_enough)} species")
    print(f"   Needs augmentation (<{MIN_RECORDINGS}): {len(needs_augmentation)} species")
    print(f"   No audio: {len(no_audio)} species")
    
    if no_audio:
        print(f"\n⚠️  Species with no audio:")
        for species, count in no_audio.items():
            print(f"      - {species}")
    
    if not needs_augmentation:
        print("\n✅ All species have sufficient audio!")
        return
    
    print(f"\n🔊 Species to augment:")
    for species, count in needs_augmentation.items():
        target = MIN_RECORDINGS - count
        print(f"   {species:40s} {count:2d} → need {target:2d} more")
    
    # Augment each species
    total_augmented = 0
    
    print(f"\n🚀 Starting augmentation...")
    print("=" * 70)
    
    for idx, (bird_folder, original_count) in enumerate(needs_augmentation.items(), 1):
        print(f"\n[{idx}/{len(needs_augmentation)}] {bird_folder} ({original_count} originals)")
        
        sounds_dir = os.path.join(BASE_DATA_DIR, bird_folder, "sounds")
        
        # Get existing audio files
        audio_files = [f for f in os.listdir(sounds_dir) 
                       if f.lower().endswith(('.mp3', '.wav', '.ogg', '.flac'))
                       and not f.endswith('_augmented.json')]  # Skip metadata
        
        # Create augmented directory
        aug_dir = os.path.join(sounds_dir, "augmented")
        os.makedirs(aug_dir, exist_ok=True)
        
        augmented_files = []
        
        # Augment each file
        for audio_file in audio_files:
            audio_path = os.path.join(sounds_dir, audio_file)
            base_name = os.path.splitext(audio_file)[0]
            
            try:
                aug_files = augment_audio(audio_path, aug_dir, base_name)
                augmented_files.extend(aug_files)
            except Exception as e:
                print(f"         ❌ Error: {e}")
        
        # Save augmentation metadata
        aug_metadata = {
            "original_species": bird_folder,
            "original_count": original_count,
            "augmented_count": len(augmented_files),
            "total_count": original_count + len(augmented_files),
            "augmentation_date": np.datetime64('today').astype(str),
            "techniques": [
                "time_stretch (0.9x, 1.1x)",
                "pitch_shift (+2, -2 semitones)",
                "noise_addition",
                "volume_change (0.8x, 1.2x)",
                "time_shift",
                "combined (noise + stretch)"
            ]
        }
        
        metadata_path = os.path.join(sounds_dir, "augmentation_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(aug_metadata, f, indent=2)
        
        total_augmented += len(augmented_files)
        
        print(f"   ✅ Created {len(augmented_files)} augmented files")
        print(f"   📁 Total: {original_count + len(augmented_files)} files")
    
    # Final summary
    print("\n" + "=" * 70)
    print("✅ AUGMENTATION COMPLETE!")
    print("=" * 70)
    print(f"\n📊 Summary:")
    print(f"   Species augmented: {len(needs_augmentation)}")
    print(f"   Total augmented files: {total_augmented}")
    print(f"   Average per species: {total_augmented / len(needs_augmentation):.1f}")
    
    # Re-analyze dataset
    print("\n📊 Updated Dataset Status:")
    species_counts = analyze_dataset()
    
    # Count augmented files
    for bird_folder in needs_augmentation.keys():
        aug_dir = os.path.join(BASE_DATA_DIR, bird_folder, "sounds", "augmented")
        if os.path.exists(aug_dir):
            aug_count = len([f for f in os.listdir(aug_dir) 
                           if f.lower().endswith(('.wav', '.mp3'))])
            species_counts[bird_folder] += aug_count
    
    sufficient = sum(1 for count in species_counts.values() if count >= MIN_RECORDINGS)
    insufficient = sum(1 for count in species_counts.values() if 0 < count < MIN_RECORDINGS)
    none = sum(1 for count in species_counts.values() if count == 0)
    
    print(f"   Sufficient audio (≥{MIN_RECORDINGS}): {sufficient} species ⬆️")
    print(f"   Still need more (<{MIN_RECORDINGS}): {insufficient} species")
    print(f"   No audio: {none} species")
    
    print("\n✨ Ready for audio model training!")
    print(f"   Run: python train_audio_model.py")

if __name__ == "__main__":
    main()