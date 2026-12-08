### Util functions ###


import io, song_data, subprocess, config as c

# Parse song metadata into song object
def parse_info(data):
    # Initialize song
    song = song_data.song()

    # If it isnt real then make title empty
    if data == "":
        log_output("Data is null - using blank data")
        song.title = ""
    else:
        # If song is real
        # Split data into individual values
        buffer = io.StringIO(data)
        song.title = buffer.readline().strip()
        song.artist = buffer.readline().strip()
        song.album_cover_image = buffer.readline().strip()
        song.length = buffer.readline().strip()
        song.is_playing = buffer.readline().strip()
        song.album = buffer.readline().strip()
        song.position = buffer.readline().strip()
        
    return song

# Server sends seven newline-terminated fields per update.
# TCP can split or merge those updates, so a recv chunk is not a message.
def take_latest_complete_message(buffer):
    fields_per_message = 7
    lines = buffer.split(b"\n")
    complete_line_count = len(lines) - 1
    message_count = complete_line_count // fields_per_message

    if message_count == 0:
        return None, buffer

    # Keep only the newest full update so a queued burst does not lag the display.
    start = (message_count - 1) * fields_per_message
    end = message_count * fields_per_message
    message = b"\n".join(lines[start:end]) + b"\n"
    remaining = b"\n".join(lines[end:])
    return message.decode("utf-8"), remaining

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
    if c.output:
        with open(c.log_file, "a") as f:
            f.write(message+"\n")
            print(message)

# Truncate song information
def truncate_text(song):
    if len(song.title) > c.title_truncation_length:
        song.title = song.title[0:c.title_truncation_length] + ".."
    
    if len(song.artist) > c.info_truncation_length:
        song.artist = song.artist[0:c.info_truncation_length] + ".."
    if len(song.album) > c.info_truncation_length:
        song.album = song.album[0:c.info_truncation_length] + ".."
