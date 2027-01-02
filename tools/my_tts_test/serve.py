import http.server,os,sys,re
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
  def end_headers(s): s.send_header('Access-Control-Allow-Origin','*'); s.send_header('Accept-Ranges','bytes'); super().end_headers()
  def do_GET(s):
    r=s.headers.get('Range'); p=s.translate_path(s.path)
    if not r or not os.path.isfile(p): return super().do_GET()
    n=os.path.getsize(p); m=re.match(r'bytes=(\d+)-(\d*)',r); a=int(m[1]); b=int(m[2]) if m[2] else n-1
    s.send_response(206); s.send_header('Content-Type','audio/mpeg'); s.send_header('Content-Range',f'bytes {a}-{b}/{n}'); s.send_header('Content-Length',str(b-a+1)); s.end_headers()
    f=open(p,'rb'); f.seek(a)
    try: s.wfile.write(f.read(b-a+1))
    except Exception: pass
os.chdir(sys.argv[1]); http.server.ThreadingHTTPServer(('',int(sys.argv[2])),H).serve_forever()
