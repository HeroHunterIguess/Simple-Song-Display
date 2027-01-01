import http.server
import socketserver
import config
import fs
from functools import partial

def start_proxy():
    PORT = config.c["proxy_port"]
    DIRECTORY = fs.get_cache_directory() / ""
    Handler = partial(http.server.SimpleHTTPRequestHandler, directory=DIRECTORY)
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f'Proxy server serving at port: {PORT}')
        httpd.serve_forever()