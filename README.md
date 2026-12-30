# Simple Song Display
100% human code.

![image](/images/showcase_image.png)


Simple Song Display is a song display for a Raspberry Pi (or any* Linux machine) which receives the song information from another computer and displays it.

The information is transferred over a TCP socket - so the devices must be on the same network.

More in-depth information about the config files and how the server sends information can be found on the [wiki page](https://github.com/HeroHunterIguess/Simple-Song-Display/wiki). 

## Code status

This code may be suboptimal in several ways, and I am aware of this, I am still not great at programming, but I'm always looking to improve!

This code is all written by me, however I have used LLMs for small things like spotting bugs that I could not find myself, and to help learn enough to make certain things in this code. 

Minimal testing has been done on computers other than mine. Certain music players may also not work/cause issues (I've mainly tested on Spotify & SubTUI). 

If you find issues please create an issue, and if it is a crash include the output of `journalctl -u simple-song-server.service -n 50` as well as `journalctl -u simple-song-display.service -n 50` if the issue involves the client. 

## Features

### Installers:

There are two installer scripts: `client_install.sh` and `server_install.sh`. The server installer should be run on the computer on which you want it to check what you're listening to, it will send that information to the client to display it. These installers are made to use `pacman` to install dependencies. If you are on a distro that does not use pacman, you can still use the installers as long as you have `git` installed and you manually download the rest of the dependencies.

The server requires: `python`, and `playerctl`

The client requires: `python`, and the following python libraries: `pygame`, `pillow`, and `requests`.

The client installer will require the hostname of the computer that runs the server script, so that it can connect. 

Both the client and server install into `~/simple_song_display`.

### Uninstaller

`uninstall.sh` can be used to remove the program files, as well as the systemd services. This script can be run on both the server and client, and will uninstall either one. 

### Server:

The server hosts a TCP socket on port 7463, where it transmits data to a singular client. Subsequent clients will be unable to connect to the server. 

The server end uses `playerctl` to periodically get information (metadata, position, and if the song is paused) about the currently played song. 
This data then is formatted and sent over a TCP socket. The server checks the data every 0.4 seconds, but only sends information if something other than the position has changed (unless the position has changed by more than 1 second, then it resends position info as well). 
Each loop completes 4 `playerctl` calls: 2 metadata calls, status, and position. These calls all check the designated player sources set in `reference.py` automatically by the installer. There are two metadata calls because the album needs to be set separately since certain players may not specify it.  

Some aspects of the server can be configured, although it is not reccomended. But if you really want to, or if you just want to look, then you can do so in `~/.config/simple_song_display/server.toml`. 

### Client:

The client end of Simple Song Display is meant to be run on a Raspberry Pi or similar device with a small display (but it theoretically can run on any Linux device). 
The client first attempts to connect to a server with the set host name.

If there is no server with the IP corrosponding to the hostname available when the client starts, it will being a loop checking if the server is now running every 30 seconds until it connects. 

Once connected to the server the client begins the main update loop where it retrieves the song data, and uses `pygame` to create a window and display song information. This display is customizable via `~/.config/simple_song_display/client.toml`. 
This display can be stopped by creating a blank file named `stop_display` in the home directory (only if the display is in DirectDraw mode). 

If the server goes offline, then the client will display the clock/no media screen. When/if the server comes back it may take up to 30 seconds to reconnect as it only attempts to connect every 30 seconds. The only case where it may not reconnect is if the server silently disconnects from a bug or internet issue, where it doesnt send a disconnect packet. 

### Display

![image](/images/physical_display_updated.png)
My usage of Simple Song Display on my desk ^^

**This display is configured to either render directly on to the `/dev/fb1` framebuffer or to create a window based on `display_mode` in `client.toml`.** I personally use the CUQI 3.5" Raspberry Pi screen from Amazon with the program directly drawing onto the framebuffer. My screen uses the LCD-Show driver, however I don't think this driver should affect the rendering of Simple Song Display when rendering directly onto the framebuffer. When set to render directly on the frame buffer you may have to change framebuffer file permissions. 

If no song is currently playing, a clock (or no media screen) is rendered instead of the music display. This screen can have either a solid color background or you can designate a background image with a media link. You can enable/disable the clock in `client.toml`.

### Logging

The Simple Song Display client & server both feature a simple logging system (although it is disabled by default). If enabled, all major events or errors that occur will be printed to console, and logged to the `~/simple_song_display/simple_song_display_log.txt` or `~/simple_song_display/simple_song_server_log.txt`. You can also specify a `log_file` in the corrosponding config file to change this path. 

### Config file
Simple Song Display features configuration files called `client.toml` & `server.toml`, which are stored in `~/.config/simple_song_display`. 

The client config features variables to control fonts, font sizes, padding values, heights of different elements, colors, as well as other values. The default config was made to look normal and as good as I could make it, but you can probably make it better (or worse). If any values are removed from this file then it will use the default for that value.

The server config doesnt have many options, as its not doing a whole lot; you probably shouldnt change the things in there anyways.

## Bugs/issues

- The server can only handle a single client at a time - in the future it should be adapted to handle multiple... especially for testing while still connected on the external display.
- Installers require pacman to install dependencies.
- If you spam skip in a song (for example by spamming on the timeline on Spotify) it can cause the time to become incorrect on the client.
- Sometimes the client briefly displays a blank screen if the album cover fails to load when a new song starts.

**If you use this program, and find more bugs that are not listed, please create a GitHub issue and I will do by best to fix it (as long as it is a universal issue and not a result of your setup).**
If you find a fix for something or have an improvement, please create a pull request. 
