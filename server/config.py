### Load config.toml ###


import tomllib, os
from pathlib import Path

def load_config():
    config_path = Path.home() / ".config" / "simple_song_display"
    config_file = Path.home() / ".config" / "simple_song_display" / "server.toml"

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


default_config = """### Simple Song Server configuration ###


#############################
### Debug/logging         ###
#############################

output = false # General output/logging messages
# This must be set as an absolute filepath for output to work 
log_file = ""


#############################
### Misc                  ###
#############################

### Changing these arent really reccomended, its just here in case you really want/need to. ###

update_cycle = 0.25 # Seconds between updates
port = 7463 # Must match the client

#############################
### Artwork proxy         ###
#############################

### Disabled by default. Enable if your music player sends file:// URLs or the client doesn't have internet access

proxy_enabled = false
proxy_port = 7464
"""

c = load_config()
