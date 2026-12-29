### Render song display ###


# Imports and initalization
import pygame, utils, requests, io, datetime, time, config
from PIL import Image, ImageFilter, ImageEnhance
pygame.font.init()

# Setup fonts
main_font = pygame.font.SysFont(config.c["main_font"], config.c["main_font_size"], config.c["main_font_bold"])
secondary_font = pygame.font.SysFont(config.c["secondary_font"], config.c["secondary_font_size"], config.c["secondary_font_bold"])
tertiary_font = pygame.font.SysFont(config.c["secondary_font"], config.c["tertiary_font_size"], config.c["secondary_font_bold"], config.c["tertiary_italic"])

no_media_font = pygame.font.SysFont(config.c["main_font"], config.c["main_font_size"] * 2, config.c["main_font_bold"])
clock_font = pygame.font.SysFont(config.c["main_font"], config.c["clock_font_size"], config.c["main_font_bold"])

# Initialize cache variables
cached_album_cover_link = None
cached_album_cover_surface = None

cached_no_media_background = None
cached_processed_surface = None

cached_pause_image = None

cached_image_response = None
cached_image_link = None

# Load and return image
def load_art(song):
    global cached_image_response, cached_image_link

    if song.album_cover_image == cached_image_link:
        return cached_image_response

    # Load then cache image
    try:
        response = requests.get(song.album_cover_image, timeout=2)
        response.raise_for_status() # Ensure its not an error
    except requests.exceptions.RequestException as err:
        utils.log_output("Failed to get background image: " + str(err))
        return None
    
    # Cache and return
    cached_image_response = response
    cached_image_link = song.album_cover_image
    return cached_image_response

# Loads & formats album cover image
def load_album_image(song): 
    global cached_album_cover_surface, cached_album_cover_link

    # Check if its not real
    if song.title == "null_data":
        utils.log_output("Failed to load album cover: No song.")
        return None

    # Try to load same as before 
    if song.album_cover_image == cached_album_cover_link and cached_album_cover_surface is not None:
        return cached_album_cover_surface
    
    # Try to load new image
    try:
        response = load_art(song)
        if response is None:
            return None

        # Process/setup image
        surface = pygame.image.load(io.BytesIO(response.content))
        surface = pygame.transform.smoothscale(surface, config.c["album_cover_size"])
        cached_album_cover_link = song.album_cover_image
        cached_album_cover_surface = surface
        return surface

    # Old cover
    except requests.exceptions.RequestException as err:
        return cached_album_cover_surface

# Load & cache the blurred background
def load_blurred_background(song):
    global cached_processed_surface, cached_album_cover_link

    # Check if its not real
    if cached_album_cover_link == "null_data":
        utils.log_output("Failed to load background: No image to load")
        return None
    
    # Load same as before if its cached 
    if song.album_cover_image == cached_album_cover_link and cached_processed_surface is not None:
        return cached_processed_surface
    
    try: 
        # Get album cover image
        response = load_art(song)
        if response is None:
            return None

        # Process the image
        background_image = Image.open(io.BytesIO(response.content))
        background_image = background_image.filter(ImageFilter.GaussianBlur(radius=config.c["gaussian_blur_radius"]))
        background_image = background_image.convert("RGB")
        background_image = ImageEnhance.Brightness(background_image).enhance(config.c["background_brightness"])
        background = pygame.image.fromstring(background_image.tobytes(), background_image.size, background_image.mode)
        background = pygame.transform.smoothscale(background, (config.c["display_size"][0], config.c["display_size"][0]))
        
        # Cache it and return it
        cached_processed_surface = background
        return background
    except requests.exceptions.RequestException as err:
        return cached_processed_surface


# Render mode
def render(screen, song):
    global cached_pause_image

    # Truncate text
    utils.truncate_text(song)

    # Draw background color
    screen.fill(config.c["background_color"])

    # Process album cover into background image
    background = load_blurred_background(song)

    # Load standard album cover
    album_image_surface = load_album_image(song)

    # Draw processed background
    if background != None:
        screen.blit(background, (0, 0))

    # Save in seconds then format times
    try:
        song_position_seconds = float(song.position)
        song_length_seconds = float(song.length)
    # If it failed to convert, then it must be nothing: a bug that results from an occupied server
    except ValueError:
        # Display error
        error_surface = main_font.render("Server occupied.", True, config.c["main_text_color"])
        screen.blit(error_surface, (
            config.c["display_size"][0] / 2 - (main_font.size("Server occupied.")[0] / 2), 
            config.c["display_size"][1] / 2
        ))
        return

    song_position_formatted = utils.format_time(song.position) 
    song_length_formatted = utils.format_time(song.length)


    # Album cover
    try:
        screen.blit(album_image_surface, (
            config.c["display_size"][0] / 2 - config.c["album_cover_size"][0] / 2, 
            config.c["album_cover_height"]
        ))
    except TypeError:
        utils.log_output("Album cover failed to load/render")

    # Song name
    title_surface = main_font.render(song.title, True, config.c["main_text_color"])
    screen.blit(title_surface, (
        config.c["display_size"][0] / 2 - (main_font.size(song.title)[0] / 2), 
        config.c["spacing_one"]
    ))

    # Artist name
    artist_surface = secondary_font.render(song.artist, True, config.c["secondary_text_color"])
    screen.blit(artist_surface, (
        config.c["display_size"][0] / 2 - (secondary_font.size(song.artist)[0] / 2), 
        config.c["spacing_two"]
    ))

    # Album name
    album_surface = tertiary_font.render(song.album, True, config.c["tertiary_text_color"])
    screen.blit(album_surface, (
        config.c["display_size"][0] / 2 - (tertiary_font.size(song.album)[0] / 2), 
        config.c["spacing_three"]
    ))

    # Position in song
    if config.c["legacy_position"]:
        # Just display current time / total length
        
        position_surface = secondary_font.render(song_position_formatted + " / " + song_length_formatted, True, config.c["secondary_text_color"])
        screen.blit(position_surface, (
            config.c["display_size"][0] / 2 - (secondary_font.size(song_position_formatted+" / "+song_length_formatted)[0] / 2), 
            config.c["spacing_four"]
        ))
    else:
        # Display current time, progress bar, and total length
        screen_center = config.c["display_size"][0] / 2
        bar_width = config.c["progress_bar_width"] * config.c["display_size"][0]

        current_position_x = screen_center - (bar_width / 2) - config.c["progress_bar_text_padding"] - secondary_font.size(song_position_formatted)[0]
        total_length_x = screen_center + (bar_width / 2) + config.c["progress_bar_text_padding"]

        # Draw current position
        position_text_surface = secondary_font.render(song_position_formatted, True, config.c["secondary_text_color"])
        screen.blit(position_text_surface, (
            current_position_x, 
            config.c["spacing_four"]
        ))

        # Draw total song length
        total_length_surface = secondary_font.render(song_length_formatted, True, config.c["secondary_text_color"])
        screen.blit(total_length_surface, (
            total_length_x, 
            config.c["spacing_four"]
        ))

        # Calculate position width & placement in pixels
        position_percentage = song_position_seconds / song_length_seconds
        position_pixels = bar_width * position_percentage

        left = screen_center - (bar_width / 2)
        top = config.c["spacing_four"] + (secondary_font.size(song_position_formatted)[1] / 4)

        # Draw progress background
        pygame.draw.rect(screen, config.c["progress_background"], (left, top, bar_width, config.c["progress_bar_thickness"]), 0, config.c["progress_bar_rounding"])

        # Draw progress bar
        pygame.draw.rect(screen, config.c["progress_filled"], (left, top, position_pixels, config.c["progress_bar_thickness"]), 0, config.c["progress_bar_rounding"])
    

    # Render paused menu
    if song.is_playing == "False":
        # Darkening overlay
        overlay_surface = pygame.Surface(config.c["display_size"])
        overlay_surface.set_alpha(config.c["paused_darkening"])
        overlay_surface.fill((0,0,0))
        screen.blit(overlay_surface, (0,0))

        # Get icon if not cached
        if cached_pause_image == None:
            response = requests.get(config.c["pause_icon"], timeout=2)
            pause_surface = pygame.image.load(io.BytesIO(response.content))
            pause_surface = pygame.transform.smoothscale(pause_surface, config.c["album_cover_size"])
            cached_pause_image = pause_surface 

        # Draw it
        screen.blit(cached_pause_image, (
            config.c["display_size"][0] / 2 - config.c["album_cover_size"][0] / 2, 
            config.c["album_cover_height"]
        ))


# No media screen if no media is playing
def no_media(screen):
    global cached_no_media_background

    # Load background if there is one
    if config.c["no_media_background_image_link"] != "" and config.c["no_media_background_image"]:
        if cached_no_media_background is None:
            # Load/process image & cache
            try:
                response = requests.get(config.c["no_media_background_image_link"], timeout=2)
            except requests.exceptions.RequestException as err:
                utils.log_output("Failed to get background image: " + str(err))
                return None
            background_image = pygame.image.load(io.BytesIO(response.content))
            background_image = pygame.transform.smoothscale(background_image, config.c["display_size"])

            cached_no_media_background = background_image
            # Draw background image
            screen.blit(background_image, (0, 0))
        else:
            screen.blit(cached_no_media_background, (0, 0))
    else:
        screen.fill(config.c["background_color"])
    
    # Darken background image
    overlay_surface = pygame.Surface(config.c["display_size"])
    overlay_surface.set_alpha(config.c["paused_darkening"])
    overlay_surface.fill((0,0,0))
    screen.blit(overlay_surface, (0,0))

    # Draw text (clock or no media message)
    if config.c["no_media_clock"]:
        
        # Get current time
        current_time = datetime.datetime.now().strftime("%I:%M")
        clock_surface = clock_font.render(current_time, True, config.c["main_text_color"])

        # Render on screen
        screen.blit(clock_surface, (
            (config.c["display_size"][0] / 2) - clock_font.size(current_time)[0] / 2, 
            (config.c["display_size"][1] / 2) - (config.c["clock_font_size"] / 3)) 
        )
    else:
        info_surface = no_media_font.render(config.c["no_media_message"], True, config.c["main_text_color"])

        # Render on screen
        screen.blit(info_surface, (
            (config.c["display_size"][0] / 2) - no_media_font.size(config.c["no_media_message"])[0] / 2, 
            (config.c["display_size"][1] / 2) - (config.c["main_font_size"] * 2) / 2)
        )

# Convert pygame surface into framebuffer
def convert_screen_format_and_draw(screen):
    with open("/dev/fb1", "wb") as fb:
        fb.write(screen.convert(16, 0).get_buffer())

# Decide which drawing mode and show it
def decide_mode_and_draw(screen, direct):
    if direct:
        # Convert rendered surface to framebuffer and draw
        convert_screen_format_and_draw(screen)
    else:
        pygame.display.flip()
