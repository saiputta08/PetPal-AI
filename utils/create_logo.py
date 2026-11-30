from pathlib import Path
from PIL import Image, ImageDraw

path = Path("assets/paw_logo.png")

image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)

white = (255, 255, 255, 255)

# Four paw toes
draw.ellipse((20, 65, 65, 125), fill=white)
draw.ellipse((72, 20, 119, 90), fill=white)
draw.ellipse((137, 20, 184, 90), fill=white)
draw.ellipse((191, 65, 236, 125), fill=white)

# Main paw pad
draw.ellipse((55, 120, 201, 232), fill=white)
draw.ellipse((80, 98, 176, 190), fill=white)

image.save(path)

print("Paw logo created successfully:", path)
