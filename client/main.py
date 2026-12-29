### Simple Song Display ###
# Display client


# Initial imports
import os, subprocess, utils, reference, config
from pathlib import Path

# Get username
username = str(subprocess.run("whoami", shell=True, capture_output=True, text=True).stdout.strip())

# Setup stuff based on display mode
direct = False
if config.c["display_mode"] == "DirectDraw":
    utils.log_output("Running on direct draw mode.")
    direct = True

# Setup and initialization
import pygame, time, socket, requests, io, rendering, song_data, datetime

pygame.display.init()
pygame.font.init()

# Initialize screen
if direct:
    utils.log_output("Initialized direct screen surface.")
    screen = pygame.Surface(config.c["display_size"])
else:
    screen = pygame.display.set_mode(config.c["display_size"])

# Set window title
pygame.display.set_caption("Simple Song Display")

# Try to load icon
try:
    icon = pygame.image.load("Simple_Song_Display_icon.png")
    pygame.display.set_icon(icon)
except pygame.error:
    utils.log_output("Failed to load window icon.")
except FileNotFoundError:
    utils.log_output("Window icon image not found.")

# Initialize current song
current_song = song_data.song()

# Remove external stop condition file
if os.path.exists(f"/home/{username}/stop_display"):
    os.remove(f"/home/{username}/stop_display")


def main():
    # Establish server connection
    try: 
        host = socket.gethostbyname(reference.server_hostname)
    except socket.gaierror as err:
        utils.log_output(f"Host IP unknown: {err}")
        utils.log_output("Looping to determine host IP")
        
        # Loop every x seconds to try to determine host by name
        while True:
            host = socket.gethostbyname(reference.server_hostname)
            running = utils.wait_and_draw(screen, direct)
            if not running:
                break

    port = config.c["port"]

    # Attempt to stop blinking console cursor
    if direct and config.c["stop_cursor_blink"]:
        utils.log_output("Stopping cursor blink...")
        utils.stop_cursor_blink()

    # Reset log file
    if config.c["output"]:
        try:
            location = config.c["log_file"]
        # No log file is specified
        except KeyError: 
            location = Path.home() / "simple_song_display" / "simple_song_display_log.txt"
        
        with open(location, "w") as f:
            f.write(str(datetime.datetime.now())+"\n\n")
            f.write("Initalizing/resetting log file.\n")


    # Loop that connects to server and runs client:
    # If server disconnects it will realize that and return to attempting a connection
    running = True
    while running:
        # Try to connect to host until it goes through
        while True:
            utils.log_output("Attemping to connect to " + host)
            try: 
                client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                client_socket.settimeout(0.25)

                client_socket.connect((host, port))

                utils.log_output(f"Connected to server: {host} at port {port}")
                break

            # Retry connection if it fails
            except OSError as err:
                utils.log_output(f"Server not found: {err}")
                utils.log_output("Waiting 30 seconds before trying again.")

                # Wait before retrying
                running = utils.wait_and_draw(screen, direct)
                if not running: 
                    break

        try:
            # Begin main loop
            utils.log_output("Beginning update loop...")
            last_tick = time.monotonic()
            next_cycle = time.monotonic()

            while running:

                # External shutdown condition
                if os.path.exists(f"/home/{username}/stop_display"):
                    utils.log_output("Shutting down.")
                    running = False

                # Make window closeable w/ space on pc
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        utils.log_output("Shutting down.")
                        running = False
                    # Close with quit/x
                    if event.type == pygame.QUIT:
                        running = False

                # Close instantly instead of finishing loop
                if running == False: break

                try: # Recieve data
                    data = client_socket.recv(1024).decode("utf-8")
                except socket.timeout:
                    data = "x"

                # Parse metadata about current song
                utils.parse_info(data, current_song)

                if current_song.title == "null_data":
                    rendering.no_media(screen)
                elif data == "o":
                    utils.log_output("Server sent disconnect packet, disconnecting.")
                    break
                else:
                    try:
                        # Check if the song position is desynced, add 1 to account for potential delay
                        if float(current_song.position) > float(current_song.length) + 1:
                            rendering.no_media(screen)
                        else:
                            rendering.render(screen, current_song)
                    # Position or length are invalid, will show server occupied warning
                    except ValueError:
                        rendering.render(screen, current_song)

                rendering.decide_mode_and_draw(screen, direct)

                if config.c["output_transfer_info"]:
                    utils.log_output(f"Recieved data:\n{data}\n")

                # Finish cycle
                now = time.monotonic()
                if current_song.is_playing == "True":
                    current_song.position += now - last_tick
                last_tick = now

                next_cycle += config.c["cycle_time"]
                time.sleep(max(0, next_cycle - time.monotonic()))

            client_socket.close()
            
        # Close client
        except KeyboardInterrupt:
            utils.log_output("Client closing from keyboard interrupt.")
            client_socket.close()
            break


main()
pygame.quit()