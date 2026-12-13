"""Create placeholder icon files for Tauri"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

# Create icons directory
icons_dir = Path("icons")
icons_dir.mkdir(exist_ok=True)

def create_icon(size, filename):
    """Create a simple placeholder icon"""
    # Create image with gradient background
    img = Image.new('RGBA', (size, size), (100, 50, 150, 255))
    draw = ImageDraw.Draw(img)
    
    # Draw a simple 3D cube shape
    # Front face
    draw.polygon([
        (size*0.3, size*0.4),
        (size*0.7, size*0.4),
        (size*0.7, size*0.8),
        (size*0.3, size*0.8)
    ], fill=(150, 100, 200, 255), outline=(200, 150, 255, 255))
    
    # Top face
    draw.polygon([
        (size*0.3, size*0.4),
        (size*0.5, size*0.2),
        (size*0.9, size*0.2),
        (size*0.7, size*0.4)
    ], fill=(180, 130, 220, 255), outline=(200, 150, 255, 255))
    
    # Right face
    draw.polygon([
        (size*0.7, size*0.4),
        (size*0.9, size*0.2),
        (size*0.9, size*0.6),
        (size*0.7, size*0.8)
    ], fill=(120, 80, 180, 255), outline=(200, 150, 255, 255))
    
    # Save
    img.save(icons_dir / filename, 'PNG')
    print(f"Created {filename} ({size}x{size})")

# Create PNG icons
create_icon(32, "32x32.png")
create_icon(128, "128x128.png")
create_icon(256, "128x128@2x.png")
create_icon(512, "icon.png")

print("\nCreating ICO file (Windows)...")
# Create .ico file (Windows)
img = Image.new('RGBA', (256, 256), (100, 50, 150, 255))
draw = ImageDraw.Draw(img)
draw.polygon([
    (256*0.3, 256*0.4),
    (256*0.7, 256*0.4),
    (256*0.7, 256*0.8),
    (256*0.3, 256*0.8)
], fill=(150, 100, 200, 255), outline=(200, 150, 255, 255))
draw.polygon([
    (256*0.3, 256*0.4),
    (256*0.5, 256*0.2),
    (256*0.9, 256*0.2),
    (256*0.7, 256*0.4)
], fill=(180, 130, 220, 255), outline=(200, 150, 255, 255))
draw.polygon([
    (256*0.7, 256*0.4),
    (256*0.9, 256*0.2),
    (256*0.9, 256*0.6),
    (256*0.7, 256*0.8)
], fill=(120, 80, 180, 255), outline=(200, 150, 255, 255))
img.save(icons_dir / "icon.ico", format='ICO', sizes=[(256, 256)])
print("Created icon.ico")

print("\nCreating ICNS file (macOS)...")
# For ICNS, we'll just create a placeholder file (requires pillow-icns or manual conversion)
# For now, copy the PNG as a placeholder
img.save(icons_dir / "icon.icns", format='PNG')
print("Created icon.icns (PNG format - convert to real ICNS for macOS release)")

print("\n✅ All icon files created successfully!")
print("Icons are placeholder designs. Replace with professional icons for production.")
