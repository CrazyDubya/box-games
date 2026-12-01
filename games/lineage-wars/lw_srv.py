import http.server,os
pass
class H(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        n=int(self.headers.get('content-length',0));open('lw_state.json','wb').write(self.rfile.read(n));self.send_response(200);self.end_headers()
    def log_message(self,*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8077),H).serve_forever()
