### Load config.toml ###

import tomllib, os
from pathlib import Path


def load_config():
    config_path = Path.home() / ".config" / "simple_song_display"
    config_file = Path.home() / ".config" / "simple_song_display" / "client.toml"

    if not os.path.exists(config_path):
        os.makedirs(config_path)

    # Try to create config if it doesnt exist
    try:
        with open(config_file, "x") as conf:
            conf.write(default_config)
    except FileExistsError:
        pass

    # Get default dict
    config = tomllib.loads(default_config)

    # Load config
    with open(config_file, "rb") as conf:
        user_config = tomllib.load(conf)

    # Update config variables
    for key in user_config:
        config[key] = user_config[key]
    
    return config


default_config = """### Simple Song Display configuration ###

# Colors are in RGB, 
# Images are direct links, make sure the link wont expire if you change it


#############################
### Appearance            ###
#############################

# Options are: "Windowed" or "DirectDraw"
display_mode = "Windowed"
# DirectDraw will draw to the following framebuffer 
# Default is /dev/fb1
frame_buffer = "1"

background_color = [ 30, 30, 30 ]

display_size = [ 480, 320 ]

album_cover_height = 8
album_cover_size = [ 182, 182 ]

gaussian_blur_radius = 21
background_image_size = [ 480, 480 ]

background_brightness = 0.4

legacy_position = false # When enabled the progress bar is not shown, the time is just written

progress_bar_width = 0.4 # Percentage of screen width, 0-1
progress_bar_text_padding = 9
progress_bar_thickness = 8
progress_bar_rounding = 2

progress_background = [ 40, 40, 40 ] # Progress bar background color
progress_filled = [ 205, 205, 205 ] # Filled in song progress bar color


#############################
### Text                  ###
#############################

main_text_color = [ 255, 255, 255 ]
secondary_text_color = [ 180, 180, 180 ]
tertiary_text_color = [ 155, 155, 155 ]

main_font = "Gotham Medium"
main_font_bold = false
secondary_font = "Gotham Light"
secondary_font_bold = false

main_font_size = 36
secondary_font_size = 29
tertiary_font_size = 24

clock_font_size = 144

tertiary_italic = true

# Text spacing
# This is the height of each line of text from the top
spacing_one = 197
spacing_two = 233
spacing_three = 264
spacing_four = 290


#############################
### Debug                 ###
#############################

# Both require a log_file to be specified in misc section

output = false # General output/logging messages
output_transfer_info = false # Output the data recieved in each transfer


#############################
### No media screen       ###
#############################

no_media_background_image = true # If true displays the image below, otherwise it displays background_color
no_media_background_image_link = "https://raylees-void.neocities.org/image_storage/The_Arcadian_or_Pastoral_State.jpg"

no_media_clock = true # Show clock if no media is playing
no_media_message = "No media." # Disregarded if no_media_clock is true


#############################
### Misc                  ###
#############################

title_truncation_length = 36 # Length of a song title of text before its cut off 
info_truncation_length = 54 # Length of info before its cut off

pause_icon = "https://raylees-void.neocities.org/image_storage/paused.png"
paused_darkening = 140

log_file = ""

# Try to force stop blinking console cursor when in DirectDraw mode
stop_cursor_blink = false

# These are not reccomended to be changed
retry_timer = 30 # Seconds between server connection attempts
cycle_time = 0.5 # Time between each refresh (seconds)
port = 7463 # Must match the server
"""

c = load_config()
