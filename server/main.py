### Simple Song Server ###
### This gets currently playing song info and sends it to a client ###


import subprocess, time, socket, utils, reference

def main():
    # Setup server vars
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    host = "0.0.0.0"
    port = 7463

    # Try to start server
    try:
        server_socket.bind((host, port))
    except OSError as err:
        print("Port likely in use:", err)
        return
    
    server_socket.listen(5)

    print("Server started on port:", str(port))


    # Info loop
    while True:
        try:
            # Accept client connecting
            client_socket, address = server_socket.accept()
            client_socket.settimeout(0.4)
            print("Connected to by address:", str(address))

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
                        print("Data failed to send:", str(err))
                        break
                
                # Detect client disconnection
                try:
                    if client_socket.recv(1024) == b"":
                        print("Client disconnected")
                        break  
                except socket.timeout:
                    pass # Continue as normal
                except OSError:
                    print("Client disconnected")
                    break # Any socket related error killing the client


        # Stop server
        except KeyboardInterrupt as err:
            print("\nStopping server... ")
            try: utils.stop_server(client_socket, server_socket)
            except UnboundLocalError as err:
                print("`client_socket` not bound. Was stopping anyways.")
            break
        except Exception as err:
            print("\nAn error has occured, stopping server:",str(err))
            try: utils.stop_server(client_socket, server_socket)
            except UnboundLocalError as err:
                print("`client_socket` not bound. Was stopping anyways.")
            break

main()
