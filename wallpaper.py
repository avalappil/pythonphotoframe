import os
import pygame
from PIL import Image, ImageOps
import time

def get_image_files(folder_path):
    """Retrieve all image files from the folder."""
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.gif')
    return [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.lower().endswith(supported_formats)]

def display_images_fullscreen(image_files):
    """Display images in fullscreen mode."""
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Image Viewer")
    pygame.mouse.set_visible(False)  # Hide the mouse cursor
    clock = pygame.time.Clock()

    last_refresh = time.time()
    refresh_interval = 3600 #30 minutes in seconds
    display_interval = 60   #1 minute in seconds
    i = 0
    while True:
        # Refresh image list every 30 minutes
        if time.time() - last_refresh > refresh_interval:
            image_files = get_image_files(folder_path)
            last_refresh = time.time()
            if not image_files:
                print("No images found in the specified folder.")
                break
            i = 0  # Reset index if list changes
        image_file = image_files[i % len(image_files)]
        try:
            img = Image.open(image_file)
            img = img.convert("RGB")
            
            # Fixed border size in pixels (constant for all images)
            border_px = 50  # Adjust this value for desired border thickness
            
            # Calculate the size for the image (screen minus border on all sides)
            screen_width, screen_height = screen.get_size()
            image_area_width = screen_width - (2 * border_px)
            image_area_height = screen_height - (2 * border_px)
            
            # Resize image to fill the available space (maintaining aspect ratio, may crop)
            try:
                resample = Image.Resampling.LANCZOS
            except AttributeError:
                resample = Image.LANCZOS
            
            # Calculate scaling to fill the area
            img_aspect = img.width / img.height
            area_aspect = image_area_width / image_area_height
            
            if img_aspect > area_aspect:
                # Image is wider, fit to height
                new_height = image_area_height
                new_width = int(new_height * img_aspect)
            else:
                # Image is taller, fit to width
                new_width = image_area_width
                new_height = int(new_width / img_aspect)
            
            img = img.resize((new_width, new_height), resample)
            
            # Crop to exact size if needed (center crop)
            if new_width > image_area_width or new_height > image_area_height:
                left = (new_width - image_area_width) // 2
                top = (new_height - image_area_height) // 2
                right = left + image_area_width
                bottom = top + image_area_height
                img = img.crop((left, top, right, bottom))
            
            # Create a white background with screen size
            final_image = Image.new('RGB', (screen_width, screen_height), 'white')
            
            # Paste the image with equal borders on all sides
            final_image.paste(img, (border_px, border_px))
            
            mode = final_image.mode
            size = final_image.size
            data = final_image.tobytes()
            pygame_image = pygame.image.fromstring(data, size, mode)

            # Fade in effect
            for alpha in range(0, 256, 5):
                temp_surface = pygame.Surface(screen.get_size()).convert()
                temp_surface.blit(pygame_image, (0, 0))
                temp_surface.set_alpha(alpha)
                screen.fill((0, 0, 0))
                screen.blit(temp_surface, (0, 0))
                pygame.display.flip()
                pygame.time.delay(10)

            # Show image for 5 minutes or until Escape is pressed
            start_time = time.time()
            while time.time() - start_time < display_interval:
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:  # Exit on Escape key
                            pygame.quit()
                            return
                    elif event.type == pygame.QUIT:
                        pygame.quit()
                        return
                clock.tick(100)
        except Exception as e:
            print(f"Error displaying {image_file}: {e}")
        i += 1

    pygame.quit()

if __name__ == "__main__":
    folder_path = r"/home/homesmart/Pictures"  # Static folder path
    #folder_path = r"./Pictures"  # Static folder path
    if os.path.isdir(folder_path):
        image_files = get_image_files(folder_path)
        if image_files:
            display_images_fullscreen(image_files)
        else:
            print("No images found in the specified folder.")
    else:
        print("Invalid folder path.")