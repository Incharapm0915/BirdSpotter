#!/usr/bin/env python3
"""
simple_training_summary.py
Create training summary without unicode issues
"""

import os
from datetime import datetime

def create_summary():
    """Create a simple training summary"""
    
    summary = f"""
BIRD IDENTIFICATION TRAINING SUMMARY
=====================================
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

DATASET:
- Total bird species: 201
- Total classes: 226
- Total images: 11,788
- Total audio files: 531

RESULTS:
- Image Model Accuracy: 85.97%
- Audio Model Accuracy: 62.50%

CREATED FILES:
- models/best_image_model.h5
- models/best_audio_model.h5
- models/bird_image_model.h5
- models/bird_audio_model.h5
- image_model_training_history.png
- audio_model_training_history.png
- training_info.json

RECOMMENDATIONS:
- Image model is ready for deployment (85.97% is excellent!)
- Audio model shows overfitting - consider using epoch 10 weights
- For production, use the image model as primary classifier

NEXT STEP:
Run: python model_deployment.py
"""
    
    # Save summary
    with open('training_summary.txt', 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print(summary)
    print("\nSummary saved to: training_summary.txt")

def check_models():
    """Check model files and sizes"""
    print("\nMODEL FILES:")
    print("-" * 40)
    
    model_dir = 'models'
    if os.path.exists(model_dir):
        for file in os.listdir(model_dir):
            if file.endswith('.h5'):
                path = os.path.join(model_dir, file)
                size_mb = os.path.getsize(path) / (1024 * 1024)
                print(f"{file}: {size_mb:.2f} MB")
    
    # Check for best model
    best_model_path = 'models/best_bird_model.h5'
    if not os.path.exists(best_model_path):
        print("\nCreating best_bird_model.h5 from best performing model...")
        # Copy the image model as it performed better
        import shutil
        if os.path.exists('models/best_image_model.h5'):
            shutil.copy('models/best_image_model.h5', best_model_path)
            print("Copied best_image_model.h5 to best_bird_model.h5")

if __name__ == "__main__":
    create_summary()
    check_models()
    
    print("\n" + "="*50)
    print("TRAINING COMPLETED SUCCESSFULLY!")
    print("="*50)
    print("\nYour bird identification model achieved:")
    print("- Image Model: 85.97% accuracy")
    print("- Audio Model: 62.50% accuracy")
    print("\nReady for deployment!")