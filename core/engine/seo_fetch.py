"""Restricted HTTPS retrieval, pinned to a validated public IPv4 address."""
import socket
import ssl
import http.client
import ipaddress
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

AGENT="NexoraAudit"
def target(url):
    p=urlsplit(url)
    if p.scheme!="https" or not p.hostname or p.username or p.password or p.port not in (None,443) or p.fragment: raise ValueError("Use a public HTTPS URL without credentials or fragments")
    host=p.hostname.encode("idna").decode("ascii")
    if not all(c.isalnum() or c in ".-" for c in host): raise ValueError("Invalid hostname")
    addresses={x[4][0] for x in socket.getaddrinfo(host,443,socket.AF_INET,socket.SOCK_STREAM)}
    if not addresses or any(not ipaddress.ip_address(a).is_global or ipaddress.ip_address(a).is_multicast for a in addresses): raise ValueError("Non-public destination rejected")
    path=p.path or "/"
    if p.query: path+="?"+p.query
    return host,sorted(addresses)[0],path

class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self,host,ip):
        super().__init__(host,443,timeout=8,context=ssl.create_default_context())
        self.ip=ip
    def connect(self):
        raw=socket.create_connection((self.ip,443),self.timeout)
        try: self.sock=self._context.wrap_socket(raw,server_hostname=self.host)
        except BaseException: raw.close(); raise

def retrieve(host,ip,path,limit):
    c=PinnedHTTPS(host,ip)
    try:
        c.request("GET",path,headers={"User-Agent":AGENT,"Accept-Encoding":"identity","Connection":"close"})
        r=c.getresponse()
        if r.status==404 and path=="/robots.txt": return None,""
        if r.status!=200: raise ValueError("Website returned HTTP "+str(r.status)+"; redirects are not followed")
        if r.getheader("Content-Encoding","identity").lower()!="identity": raise ValueError("Compressed responses unsupported")
        content=r.read(limit+1)
        if len(content)>limit: raise ValueError("Response exceeds size limit")
        return content.decode("utf-8",errors="replace"),r.getheader("Content-Type","")
    finally: c.close()

def fetch_page(url):
    host,ip,path=target(url)
    robots,_=retrieve(host,ip,"/robots.txt",100000)
    if robots is not None:
        parser=RobotFileParser()
        parser.parse(robots.splitlines())
        if not parser.can_fetch(AGENT,url): raise ValueError("Robots directives disallow retrieval")
    html,kind=retrieve(host,ip,path,500000)
    if kind.split(";")[0].strip().lower() not in ("text/html","application/xhtml+xml"): raise ValueError("Response is not HTML")
    return html
