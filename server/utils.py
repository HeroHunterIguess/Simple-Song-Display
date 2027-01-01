### Get info of currently playing media ###


import subprocess, reference, config
from pathlib import Path

last_good_data = None

def get_current_playing():
    global last_good_data

    try:
        # Get position and song metadata
        position = subprocess.run(["playerctl", f"--player={reference.source_one},{reference.source_two}", "position"], capture_output=True, text=True, timeout=1, check=False).stdout.strip() 
        metadata = subprocess.run(["playerctl", f"--player={reference.source_one},{reference.source_two}", "metadata", "--format", "{{title}}\t{{artist}}\t{{mpris:artUrl}}\t{{mpris:length}}"], capture_output=True, text=True, timeout=1, check=False).stdout.strip()
        status = subprocess.run(["playerctl", f"--player={reference.source_one},{reference.source_two}", "status"], capture_output=True, text=True, timeout=1, check=False).stdout.strip()
        album = "" # Seperately define album in case there isnt one specified
        album = subprocess.run(["playerctl", f"--player={reference.source_one},{reference.source_two}", "metadata", "--format", "{{album}}"], capture_output=True, text=True, timeout=1, check=False).stdout.strip() 

        # If nothing is playing, set it all to null_data
        if metadata == "":
            title = "null_data"
            artist = "null_data"
            artURL = "null_data"
            length = "null_data"
            album = "null_data"
            position = "null_data"
        # Set correct metadata
        else:
            status = (status == "Playing")
            title, artist, artURL, length = metadata.split("\t")

        # Convert length to seconds
        if length != "null_data":
            length = int(length) / 1000000

        # Save and return good data
        last_good_data = (status, title, artist, artURL, album, length, position)
        return last_good_data
        
    # Return last good data if subprocess times out
    except subprocess.TimeoutExpired:
        print("Playerctl timeout, using last known good data")

        if last_good_data is not None:
            return last_good_data

# Data format in song_data & last_song_data:
# paused, title, artist, artURL, album, length, position
# 
# Get song information and create the packet to send
def format_data(song_data, last_song_data):
    packet = ""

    # If its a new song
    if song_data[1] != last_song_data[1]:
        packet="s\n"
        packet+=str(song_data[0])+"\n"
        packet+=str(song_data[1])+"\n"
        packet+=song_data[2]+"\n"
        packet+=song_data[3]+"\n"
        packet+=song_data[4]+"\n"
        packet+=str(song_data[5])+"\n" # In case user instantly pauses
        packet+=str(song_data[6])+"\n" # In case user instantly skips through
        return packet

    if last_song_data[6] != "null_data":
        if ((float(song_data[6]) > float(last_song_data[6])+1) or (float(song_data[6]) < float(last_song_data[6])-1)) or song_data[0] != last_song_data[0]:
            packet="n\n"
            packet+=str(song_data[6])+"\n"
            packet+=str(song_data[0])+"\n" # In case user instantly pauses

    return packet

# Run close functions if client is still connected
def stop_server(client_socket, server_socket):
    try:
        client_socket.send(b"o")
        server_socket.close()
    except BrokenPipeError as err:
        print("Client already offline")

# Add message to log file
def log_output(message):
    if config.c["output"]:
        print(message)
        
        try:
            location = config.c["log_file"]

            # Prevent empty paths
            if location == "":
                location = Path.home() / "simple_song_display" / "simple_song_server_log.txt"
        # No log file is specified
        except KeyError: 
            location = Path.home() / "simple_song_display" / "simple_song_server_log.txt"
        
        # Write to file
        with open(location, "a") as f:
            f.write(message+"\n")
