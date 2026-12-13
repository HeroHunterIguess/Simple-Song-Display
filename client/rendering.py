### Render song display ###


# Imports and initalization
import pygame, utils, requests, io, datetime, time, config as c 
from PIL import Image, ImageFilter, ImageEnhance
pygame.font.init()

# Setup fonts
main_font = pygame.font.SysFont(c.main_font, c.main_font_size, c.main_font_bold)
secondary_font = pygame.font.SysFont(c.secondary_font, c.secondary_font_size, c.secondary_font_bold)
tertiary_font = pygame.font.SysFont(c.secondary_font, c.tertiary_font_size, c.secondary_font_bold, c.tertiary_italic)

no_media_font = pygame.font.SysFont(c.main_font, c.main_font_size * 2, c.main_font_bold)
clock_font = pygame.font.SysFont(c.main_font, c.clock_font_size, c.main_font_bold)

# Initialize album cover cache
cached_album_cover_surface = None
cached_album_cover_link = None


# Loads image with given url
def load_image(song): 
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
        try:
            response = requests.get(song.album_cover_image, timeout=2)
        except requests.exceptions.RequestException as err:
            utils.log_output("Failed to get background image: " + str(err))
            return None
        surface = pygame.image.load(io.BytesIO(response.content))
        surface = pygame.transform.smoothscale(surface, c.album_cover_size)
        cached_album_cover_link = song.album_cover_image
        cached_album_cover_surface = surface
        return surface

    # Old cover
    except requests.exceptions.RequestException as err:
        return cached_album_cover_surface

# Load and cache the blurred background
cached_blurred_background_surface = None

def load_blurred_background(song):
    global cached_blurred_background_surface, cached_album_cover_link

    # Check if its not real
    if cached_album_cover_link == "null_data":
        utils.log_output("Failed to load background: No image to load")
        return None
    
    # Load same as before if its cached 
    if song.album_cover_image == cached_album_cover_link and cached_blurred_background_surface is not None:
        return cached_blurred_background_surface
    
    try: 
        # Get album cover image
        try:
            response = requests.get(song.album_cover_image, timeout=2)
        except requests.exceptions.RequestException as err:
            utils.log_output("Failed to get background image: " + str(err))
            return None

        # Process the image
        background_image = Image.open(io.BytesIO(response.content))
        background_image = background_image.filter(ImageFilter.GaussianBlur(radius=c.gaussian_blur_radius))
        background_image = background_image.convert("RGB")
        background_image = ImageEnhance.Brightness(background_image).enhance(c.background_brightness)
        background = pygame.image.fromstring(background_image.tobytes(), background_image.size, background_image.mode)
        background = pygame.transform.smoothscale(background, c.background_image_size)
        
        # Cache it and return it
        cached_blurred_background_surface = background
        return background
    except requests.exceptions.RequestException as err:
        return cached_blurred_background_surface


# Render mode
def render(screen, song):

    # Truncate text
    utils.truncate_text(song)

    # Save in seconds then format times
    song_position_seconds = float(song.position)
    song_length_seconds = float(song.length)

    song_position_formatted = utils.format_time(song.position) 
    song_length_formatted = utils.format_time(song.length)

    # Process album cover into background image
    background = load_blurred_background(song)

    # Load standard album cover
    album_image_surface = load_image(song)

    # Draw processed background
    if background != None:
        screen.blit(background, (0, 0))

    # Album cover
    try:
        screen.blit(album_image_surface, (
            c.display_size[0] / 2 - c.album_cover_size[0] / 2, 
            c.album_cover_height
        ))
    except TypeError:
        utils.log_output("Album cover failed to load/render")

    # Song name
    title_surface = main_font.render(song.title, True, c.main_text_color)
    screen.blit(title_surface, (
        c.display_size[0] / 2 - (main_font.size(song.title)[0] / 2), 
        c.spacing_one
    ))

    # Artist name
    artist_surface = secondary_font.render(song.artist, True, c.secondary_text_color)
    screen.blit(artist_surface, (
        c.display_size[0] / 2 - (secondary_font.size(song.artist)[0] / 2), 
        c.spacing_two
    ))

    # Album name
    album_surface = tertiary_font.render(song.album, True, c.tertiary_text_color)
    screen.blit(album_surface, (
        c.display_size[0] / 2 - (tertiary_font.size(song.album)[0] / 2), 
        c.spacing_three
    ))

    # Position in song
    if c.legacy_position:
        # Just display current time / total length
        
        position_surface = secondary_font.render(song_position_formatted + " / " + song_length_formatted, True, c.secondary_text_color)
        screen.blit(position_surface, (
            c.display_size[0] / 2 - (secondary_font.size(song_position_formatted+" / "+song_length_formatted)[0] / 2), 
            c.spacing_four
        ))
    else:
        # Display current time, progress bar, and total length
        screen_center = c.display_size[0] / 2
        bar_width = c.progress_bar_width * c.display_size[0]

        current_position_x = screen_center - (bar_width / 2) - c.progress_bar_text_padding - secondary_font.size(song_position_formatted)[0]
        total_length_x = screen_center + (bar_width / 2) + c.progress_bar_text_padding

        # Draw current position
        position_text_surface = secondary_font.render(song_position_formatted, True, c.secondary_text_color)
        screen.blit(position_text_surface, (
            current_position_x, 
            c.spacing_four
        ))

        # Draw total song length
        total_length_surface = secondary_font.render(song_length_formatted, True, c.secondary_text_color)
        screen.blit(total_length_surface, (
            total_length_x, 
            c.spacing_four
        ))

        # Calculate position width & placement in pixels
        position_percentage = song_position_seconds / song_length_seconds
        position_pixels = bar_width * position_percentage

        left = screen_center - (bar_width / 2)
        top = c.spacing_four + (secondary_font.size(song_position_formatted)[1] / 4)

        # Draw progress background
        pygame.draw.rect(screen, c.progress_background, (left, top, bar_width, c.progress_bar_thickness), 0, c.progress_bar_rounding)

        # Draw progress bar
        pygame.draw.rect(screen, c.progress_filled, (left, top, position_pixels, c.progress_bar_thickness), 0, c.progress_bar_rounding)
    

    # Render paused menu
    if song.is_playing == "False":
        overlay_surface = pygame.Surface(c.display_size)
        overlay_surface.set_alpha(c.paused_darkening)
        overlay_surface.fill((0,0,0))
        screen.blit(overlay_surface, (0,0))

        # Try to get and display pause icon
        try:
            response = requests.get(c.pause_icon, timeout=2)

            pause_surface = pygame.image.load(io.BytesIO(response.content))
            pause_surface = pygame.transform.smoothscale(pause_surface, c.album_cover_size)

            screen.blit(pause_surface, (
                c.display_size[0] / 2 - c.album_cover_size[0] / 2, 
                c.album_cover_height
            ))

        except (requests.exceptions.RequestException, pygame.error) as err:
            utils.log_output("Failed to get or load pause icon: " + str(err))


cached_no_media_background = None

# No media screen if no media is playing
def no_media(screen):
    global cached_no_media_background

    # Load background if there is one
    if c.no_media_background_image_link != "" and c.no_media_background_image:
        if cached_no_media_background is None:
            try:
                response = requests.get(c.no_media_background_image_link, timeout=2)
                background_image = pygame.image.load(io.BytesIO(response.content))
                background_image = pygame.transform.smoothscale(background_image, c.display_size)

                cached_no_media_background = background_image
            except requests.exceptions.RequestException as err:
                utils.log_output("Failed to get no media background: " + str(err))
                screen.fill(c.background_color) 
                return

            # Draw background image
            screen.blit(background_image, (0, 0))
        else:
            screen.blit(cached_no_media_background, (0, 0))
    else:
        screen.fill(c.background_color)
    
    # Darken background image
    overlay_surface = pygame.Surface(c.display_size)
    overlay_surface.set_alpha(c.paused_darkening)
    overlay_surface.fill((0,0,0))
    screen.blit(overlay_surface, (0,0))

    # Draw text (clock or no media message)
    if c.no_media_clock:
        
        # Get current time
        current_time = datetime.datetime.now().strftime("%I:%M")
        clock_surface = clock_font.render(current_time, True, c.main_text_color)

        # Render on screen
        screen.blit(clock_surface, (
            (c.display_size[0] / 2) - clock_font.size(current_time)[0] / 2, 
            (c.display_size[1] / 2) - (c.clock_font_size / 3)) 
        )
    else:
        info_surface = no_media_font.render(c.no_media_message, True, c.main_text_color)

        # Render on screen
        screen.blit(info_surface, (
            (c.display_size[0] / 2) - no_media_font.size(c.no_media_message)[0] / 2, 
            (c.display_size[1] / 2) - (c.main_font_size * 2) / 2)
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
