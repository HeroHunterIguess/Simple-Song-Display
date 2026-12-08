# Simple Song Display
100% human code, no LLM code.

![image](/images/showcase_image.png)


Simple Song Display is a song display for a Raspberry Pi (or any* Linux machine) which receives the song information from another computer and displays it.

The information is transferred over a TCP socket - so the devices must be on the same network.

## Code status

This code may be suboptimal in several ways, and I am aware of this, I am still not great at programming, but I'm always looking to improve!

Minimal testing has been done on computers other than mine. Certain music players may also not work/cause issues. 

If you find issues please create an issue, and if it is a crash include the output of `journalctl -u simple-song-server.service -n 50` as well as `journalctl -u simple-song-display.service -n 50` if the issue involves the client. 

There is a small chance I might rewrite parts of this (mainly the server) at some point in the future in a better language like C++. 

## Features

### Installers:

There are two installer scripts: `client_install.sh` and `server_install.sh`. The server installer should be run on the computer on which you want it to check what you're listening to, it will send that information to the client to display it. These installers are made to use `pacman` to install dependencies. If you are on a distro that does not use pacman, you can still use the installers as long as you have `git` installed and you manually download the rest of the dependencies.

The server requires: `python`, and `playerctl`

The client requires: `python`, and the following python libraries: `pygame`, `pillow`, and `requests`.

The client installer will require the username of the computer that runs the server script, so that it can connect. 

Both the client and server install into `~/simple_song_display`.

### Uninstaller

`uninstall.sh` can be used to remove the program files, as well as the systemd services. This script can be run on both the server and client, and will uninstall either one. 

### Server:

The server hosts a TCP socket on port 7463, where it transmits data to a singular client. Subsequent clients will be unable to connect to the server. 

The server end uses `playerctl` to periodically get information (metadata, position, and if the song is paused) about the currently played song. 
This data then is formatted and sent over a TCP socket. The server checks the data every 0.4 seconds, but only sends information if something other than the position has changed (unless the position has changed by more than 1 second, then it resends position info as well). 
Each loop completes 4 `playerctl` calls: 2 metadata calls, status, and position. These calls all check the designated player sources set in `reference.py` when installing the program. There are two metadata calls, because album needs to be set separately since certain players do not specify it.  

### Client:

The Client end of Simple Song Display is meant to be run on a Raspberry Pi or similar device with a small display. 
The client first attempts to connect to a server with the set host name.

If there is no server with the given IP available when the client starts, it will being a loop checking if the server is now running every 30 seconds until it connects. 

Once connected to the server the client begins the main update loop where it retrieves the song data, and uses `pygame` to create a window and display song information. This display is customizable via the `config.py` file in the client code. This display can be stopped by creating a blank file named `stop_display` in the home directory (if the display is in DirectDraw mode). 

If the server goes offline, then the client will display the clock/no media screen. It will only update once every 30 seconds so the clock will be more off than it usually is. When the server comes back it may take up to 30 seconds to reconnect as it only attempts to connect every 30 seconds. 

### Display

![image](/images/physical_display_updated.png)
My usage of Simple Song Display on my desk ^^

**This display is configured to either render directly on to the `/dev/fb1` framebuffer or to create a window based on `display_mode` in `config.py`.** I personally use the CUQI 3.5" Raspberry Pi screen from Amazon with the program directly drawing onto the framebuffer. My screen uses the LCD-Show driver, however I don't think this driver should affect the rendering of Simple Song Display when rendering directly onto the framebuffer. When set to render directly on the frame buffer you may have to change file permissions. 

If no song is currently playing, a clock (or no media screen) is rendered instead of the music display. This screen can have either a solid color background or you can designate a background image with a media link. You can enable/disable the clock in `config.py`.

### Logging

The Simple Song Display client features a simple logging system (although it is disabled by default because you need to set the default `log_file` path). All major client events or errors that occur will be printed to console, and logged to the `log_file` specified in `config.py`. Logging can be enabled in `config.py`. The server only has basic logging which is printed and not written to a file. 

### Config file
The client end for Simple Song Display features a configuration file called `config.py`. This file is part of the program and cannot be stored in another directory. 

`config.py` features variables to control fonts, font sizes, padding values, heights of different elements, colors, as well as other values. The default config was made to look normal and as good as I could make it, but you can probably make it better (or worse). If you remove any variables from the config file it will cause errors and the program will not run. 

## Bugs/issues

- Not all data transfers happen at the exact same time, so the position/time indicator may update slightly inconsistently.
- The server can only handle a single client at a time - in the future it should be adapted to handle multiple... especially for testing while still connected on the external display.
- The program may have major issues or crash if an image in the config does not load (or is missing any variables).
- Sometimes the display can temporarily go dark (unsure why/how this is happening, likely due to lost data/a server not responding).
- Installers require pacman to install dependencies.

**If you use this program, and find more bugs that are not listed, please create a GitHub issue and I will do by best to fix it (as long as it is a universal issue and not a result of your setup).**
If you find a fix for something or have an improvement, please create a pull request. 
