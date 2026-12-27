### Util functions ###


import io, song_data, rendering, subprocess, pygame, time, config
from pathlib import Path

song = song_data.song("null_data", "null_data", "null_data", "null_data", "null_data", "null_data", "null_data")

# Parse updated data to save song info
def parse_info(data, song):
    buffer = io.StringIO(data)
    
    # If its full song information
    if data[0] == "s":
        buffer.readline()
        song.is_playing = buffer.readline().strip()
        song.title = buffer.readline().strip()
        song.artist = buffer.readline().strip()
        song.album_cover_image = buffer.readline().strip()
        song.album = buffer.readline().strip()
        song.length = buffer.readline().strip()
        song.position = buffer.readline().strip()
        song.position = float(song.position) if song.position != "null_data" else 0
    elif data[0] == "n":
        buffer.readline()
        song.position = buffer.readline().strip()
        song.position = float(song.position) if song.position != "null_data" else 0
        song.is_playing = buffer.readline().strip()


# Format time in seconds into minutes:seconds
def format_time(seconds):
    if seconds == "":
        return

    try:
        seconds = int(float(seconds))
    except ValueError as err:
        log_output("Error converting time units properly: " + str(err))
        seconds = int(seconds)

    # Convert/format
    minutes = seconds // 60;
    remaining_seconds = seconds % 60;

    return f"{minutes}:{remaining_seconds:02d}"

# Try to hide blinking cursor in console
def stop_cursor_blink():
    try:
        subprocess.run(["sudo", "tee", "/sys/class/graphics/fbcon/cursor_blink"], input="0", check=True, text=True)
    except OSError as err:
        log_output("Failed to disable blinking: " + str(err))

# Add message to log file
def log_output(message):
    if config.c["output"]:
        try:
            location = config.c["log_file"]

            # Prevent empty paths
            if location == "":
                location = Path.home() / "simple_song_display" / "simple_song_display_log.txt"

        # No log file is specified
        except KeyError: 
            location = Path.home() / "simple_song_display" / "simple_song_display_log.txt"
        
        # Write to file
        with open(location, "a") as f:
            f.write(message+"\n")
            print(message)

# Truncate song information
def truncate_text(song_info):
    if len(song_info.title) > config.c["title_truncation_length"]:
        song_info.title = song_info.title[0:config.c["title_truncation_length"]] + ".."
    
    if len(song_info.artist) > config.c["info_truncation_length"]:
        song_info.artist = song_info.artist[0:config.c["info_truncation_length"]] + ".."
    if len(song_info.album) > config.c["info_truncation_length"]:
        song_info.album = song_info.album[0:config.c["info_truncation_length"]] + ".."

def wait_and_draw(screen, direct):
    for i in range(config.c["retry_timer"]):
        rendering.no_media(screen)
        rendering.decide_mode_and_draw(screen, direct)
        
        # Ensure events are properly handled
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

        time.sleep(1)
    return True
