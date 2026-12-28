#!/usr/bin/env python3
"""
Serveur local pour « Zap ! » (devine la série).
- sert les fichiers statiques (index.html…)
- fait proxy vers l'API TMDB en injectant la clé lue dans .env
  -> la clé TMDB ne quitte jamais le serveur, elle n'est pas dans le jeu.

Lancer :  python server.py          (port 8000 par défaut)
          PORT=8080 python server.py
"""
import os, json, urllib.request, urllib.parse, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
TMDB = "https://api.themoviedb.org/3"


def load_key():
    key = os.environ.get("TMDB_API_KEY", "").strip()
    path = os.path.join(HERE, ".env")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k in ("TMDB_API_KEY", "TMDB_KEY") and v and not key:
                    key = v
    return key


API_KEY = load_key()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def log_message(self, fmt, *args):
        pass  # silencieux

    def _json(self, code, obj):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self.proxy()
        return super().do_GET()

    def ytcheck(self, query):
        # Teste si une vidéo YouTube est intégrable (oEmbed renvoie 200 sinon 401/403/404).
        v = dict(urllib.parse.parse_qsl(query)).get("v", "")
        ok = True
        if v:
            oe = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
                "https://www.youtube.com/watch?v=" + v, safe="")
            req = urllib.request.Request(oe, headers={"User-Agent": "devine-le-film/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=8) as r:
                    ok = (r.status == 200)
            except urllib.error.HTTPError:
                ok = False  # 400/401/403/404 : vidéo absente ou non intégrable
            except Exception:
                ok = True   # erreur réseau : dans le doute, on laisse passer
        return self._json(200, {"ok": ok})

    def proxy(self):
        rest = self.path[len("/api/"):]
        parts = urllib.parse.urlsplit(rest)
        if parts.path == "yt":
            return self.ytcheck(parts.query)
        if not API_KEY:
            return self._json(503, {"error": "TMDB_API_KEY manquante dans .env"})
        qs = [(k, v) for (k, v) in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if k != "api_key"]
        qs.append(("api_key", API_KEY))
        url = TMDB + "/" + parts.path + "?" + urllib.parse.urlencode(qs)
        req = urllib.request.Request(url, headers={
            "User-Agent": "devine-le-film/1.0",
            "Accept": "application/json",
        })
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                body = r.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except urllib.error.HTTPError as e:
            body = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except Exception:
                pass
        except Exception as e:
            self._json(502, {"error": str(e)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print("=" * 46)
    print("  Zap !  (Devine la série)")
    print("  Clé TMDB : " + ("chargée ✓" if API_KEY else "MANQUANTE — édite .env puis relance"))
    print(f"  PC       : http://localhost:{port}")
    print(f"  Réseau   : http://<IP_DE_CE_PC>:{port}")
    print("  (Ctrl+C pour arrêter)")
    print("=" * 46)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
