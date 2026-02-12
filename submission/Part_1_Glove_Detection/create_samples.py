"""
Sample Dataset Generator
========================

This script generates sample hand images for testing the glove detection system.
Since we don't have real images in the repository, this creates placeholder images
that demonstrate the system's functionality.

For production use, replace these with real images from:
- Roboflow Universe (https://universe.roboflow.com/)
- Kaggle datasets
- Your own collected images

Author: Detection Pipeline Team
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import random

def create_sample_images(output_dir='dataset/test_images', num_images=5):
    """
    Create sample images for demonstration.
    
    Args:
        output_dir: Directory to save images
        num_images: Number of sample images to create
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Creating {num_images} sample images in {output_dir}/...")
    
    for i in range(num_images):
        # Create a simple placeholder image
        width, height = 800, 600
        
        # Create background with gradient
        img = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(img)
        
        # Gradient background
        for y in range(height):
            color_value = int(200 - (y / height) * 100)
            draw.rectangle([(0, y), (width, y+1)], fill=(color_value, color_value, color_value))
        
        # Draw placeholder "hand" shapes
        num_hands = random.randint(1, 3)
        
        for j in range(num_hands):
            # Random position
            x = random.randint(100, width - 200)
            y = random.randint(100, height - 200)
            w = random.randint(100, 150)
            h = random.randint(150, 250)
            
            # Random color (simulating gloved or bare hand)
            is_gloved = random.choice([True, False])
            if is_gloved:
                # Blue/green tones for gloves
                color = (random.randint(20, 100), random.randint(100, 180), random.randint(150, 255))
            else:
                # Skin tones for bare hands
                color = (random.randint(180, 230), random.randint(140, 180), random.randint(100, 140))
            
            # Draw oval shape (simulating hand)
            draw.ellipse([x, y, x+w, y+h], fill=color, outline=(0, 0, 0), width=2)
            
            # Add label
            label = "GLOVED" if is_gloved else "BARE"
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            draw.text((x + 10, y + 10), label, fill=(255, 255, 255), font=font)
        
        # Add watermark
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        draw.text((10, 10), f"Sample Image {i+1}", fill=(255, 255, 255), font=font)
        draw.text((10, height-30), "PLACEHOLDER - Use Real Images for Production", fill=(255, 50, 50), font=font)
        
        # Save image
        filename = os.path.join(output_dir, f'sample_worker_{i+1}.jpg')
        img.save(filename, quality=95)
        print(f"  ✓ Created: {filename}")
    
    print(f"\n✓ Sample images created successfully!")
    print(f"\nIMPORTANT: These are placeholder images.")
    print("For real detection, use images from:")
    print("  - Roboflow Universe: https://universe.roboflow.com/")
    print("  - Kaggle: Search for 'hand glove detection'")
    print("  - Your own photos of hands with/without gloves")


if __name__ == "__main__":
    create_sample_images()
