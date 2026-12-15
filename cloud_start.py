"""Password-protected research review service. Requires TLS termination at host."""
import os,base64,hmac
from http.server import HTTPServer
from functools import lru_cache
from restore_data import restore
password=os.environ.get('DASHBOARD_PASSWORD','')
if len(password)<16:raise SystemExit('Set DASHBOARD_PASSWORD to a unique password of at least 16 characters in host settings.')
username=os.environ.get('DASHBOARD_USER','reach')
expected='Basic '+base64.b64encode((username+':'+password).encode()).decode()
restore()
from app import Handler
import engine as e
# Limit memory use in a small research hosting instance; requests run serially.
e.base=lru_cache(maxsize=1)(e.base.__wrapped__)
e.table=lru_cache(maxsize=2)(e.table.__wrapped__)
class Hosted(Handler):
    def authorized(self):
        if hmac.compare_digest(self.headers.get('Authorization','').encode(),expected.encode()):return True
        self.send_response(401);self.send_header('WWW-Authenticate','Basic realm="REACH Brazil research review", charset="UTF-8"');self.send_header('Cache-Control','no-store');self.send_header('Content-Length','0');self.end_headers();return False
    def do_GET(self):
        if self.path=='/healthz':return self.send('ok','text/plain')
        if self.authorized():super().do_GET()
    def do_POST(self):
        if self.authorized():self.send('{"error":"Model XML inspection is disabled on the hosted review site. Use the local dashboard or bind_stella.py to inspect confidential STELLA models."}','application/json',status=403)
    def log_message(self,format,*args):
        # Avoid logging research query strings or credentials.
        pass
port=int(os.environ.get('PORT','10000'))
print('REACH Brazil hosted review on port',port,flush=True)
HTTPServer(('0.0.0.0',port),Hosted).serve_forever()
