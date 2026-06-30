#!/usr/bin/env python3
"""
fix_training_info_json.py
Fix the JSON serialization error and save training info
"""

import json
import numpy as np
import os
from datetime import datetime

class NumpyEncoder(json.JSONEncoder):
    """Custom encoder to handle numpy types"""
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)

def save_training_info():
    """Save the training information with proper encoding"""
    
    # Load class indices
    with open('image_class_indices.json', 'r') as f:
        class_indices = json.load(f)
    
    # Training information from your results
    training_info = {
        'dataset_path': r"D:\vinuu\Biids\bird_dataset",
        'num_species': 201,
        'num_classes': 226,
        'total_images': 11788,
        'total_sounds': 531,
        'image_model_accuracy': 0.8597,
        'audio_model_accuracy': 0.6250,
        'training_date': datetime.now().isoformat(),
        'class_indices': class_indices,
        'audio_training_info': {
            'audio_files_processed': 451,
            'audio_model_trained': True,
            'audio_validation_samples': 80
        },
        'tensorflow_version': '2.20.0-rc0',
        'model_architecture': 'MobileNetV2',
        'training_results': {
            'image_model': {
                'final_accuracy': 0.8597,
                'final_loss': 0.5208,
                'best_epoch_accuracy': 0.8597,
                'training_time': 'approx 3.5 hours'
            },
            'audio_model': {
                'final_accuracy': 0.6250,
                'final_loss': 1.7154,
                'best_epoch_accuracy': 0.9625,  # From epoch 10 of phase 1
                'note': 'Overfitting detected in phase 2'
            }
        }
    }
    
    # Save with custom encoder
    with open('training_info.json', 'w') as f:
        json.dump(training_info, f, indent=2, cls=NumpyEncoder)
    
    print("✅ Training info saved successfully!")
    
    # Also save a summary
    summary = f"""
🐦 BIRD IDENTIFICATION TRAINING SUMMARY
=====================================
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 Dataset:
- Total bird species: 201
- Total classes: 226
- Total images: 11,788
- Total audio files: 531

🎯 Results:
- Image Model Accuracy: 85.97%
- Audio Model Accuracy: 62.50%

📁 Created Files:
- models/best_image_model.h5
- models/best_audio_model.h5
- models/bird_image_model.h5
- models/bird_audio_model.h5
- image_model_training_history.png
- audio_model_training_history.png
- training_info.json

💡 Recommendations:
- Image model is ready for deployment (85.97% is excellent!)
- Audio model shows overfitting - consider using epoch 10 weights
- For production, use the image model as primary classifier

🚀 Next Step:
Run: python model_deployment.py
"""
    
    with open('training_summary.txt', 'w') as f:
        f.write(summary)
    
    print("\n" + summary)

def check_created_files():
    """Check what files were created"""
    print("\n📁 CHECKING CREATED FILES:")
    print("-" * 40)
    
    files_to_check = [
        'models/best_image_model.h5',
        'models/best_audio_model.h5',
        'models/bird_image_model.h5',
        'models/bird_audio_model.h5',
        'image_model_training_history.png',
        'audio_model_training_history.png',
        'image_class_indices.json',
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            print(f"✅ {file_path} ({size:.2f} MB)")
        else:
            print(f"❌ {file_path} (not found)")

if __name__ == "__main__":
    save_training_info()
    check_created_files()
    
    print("\n✅ TRAINING COMPLETED SUCCESSFULLY!")
    print("🎉 Your bird identification model is ready!")
    print("\n📱 To deploy for Flutter app, run:")
    print("   python model_deployment.py")