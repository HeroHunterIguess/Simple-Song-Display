### Simple Song Server ###
# This gets currently playing song info and sends it to a client


import subprocess, time, socket, utils, reference, config


def main():
    # Setup server vars
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    host = "0.0.0.0"
    port = config.c["port"]

    # Try to start server
    try:
        server_socket.bind((host, port))
    except OSError as err:
        utils.log_output(f"Port likely in use: {err}")
        return
    
    server_socket.listen(5)

    utils.log_output(f"Server started on port: {port}")


    # Info loop
    while True:
        try:
            # Accept client connecting
            client_socket, address = server_socket.accept()
            client_socket.settimeout(config.c["update_cycle"])
            utils.log_output(f"Connected to by address: {address}")

            last_song_data = [""] * 6

            while True:
                # Get all relevant info about current song
                song_data = [*utils.get_current_playing()]

                # Format data into the correct packet
                info = utils.format_data(song_data, last_song_data)
                last_song_data = song_data

                # Try to send data
                if info != "":
                    try: 
                        client_socket.send(info.encode("utf-8"))
                    # End loop if client disconnects
                    except Exception as err:
                        utils.log_output(f"Data failed to send: {err}")
                        break
                
                # Detect client disconnection
                try:
                    if client_socket.recv(1024) == b"":
                        utils.log_output("Client disconnected")
                        break
                except socket.timeout:
                    pass # If it times out then client is still connected: continue as normal
                except OSError:
                    utils.log_output("Client disconnected")
                    break # Any socket related error killing the client


        # Stop server
        except KeyboardInterrupt as err:
            utils.log_output("\nStopping server... ")
            try: utils.stop_server(client_socket, server_socket)
            except UnboundLocalError as err:
                utils.log_output("`client_socket` not bound. Was stopping anyways.")
            break
        except Exception as err:
            utils.log_output(f"\nAn error has occured, stopping server: {err}")
            try: utils.stop_server(client_socket, server_socket)
            except UnboundLocalError as err:
                utils.log_output("`client_socket` not bound. Was stopping anyways.")
            break

main()
