// Netlify Function : proxy vers l'API TMDB.
// La clé est lue dans la variable d'environnement Netlify TMDB_API_KEY
// (configurée dans l'interface Netlify, JAMAIS dans le code) → elle reste côté serveur.
//
// Le front appelle /api/<chemin>?<params>, redirigé ici par netlify.toml.

const TMDB = "https://api.themoviedb.org/3";

function json(code, obj) {
  return {
    statusCode: code,
    headers: { "Content-Type": "application/json; charset=utf-8" },
    body: JSON.stringify(obj),
  };
}

exports.handler = async (event) => {
  // chemin : enlève le préfixe /api/ ou /.netlify/functions/tmdb/
  let path = (event.path || "").replace(/^\/(?:\.netlify\/functions\/tmdb|api)\/?/, "");
  const params = new URLSearchParams(event.rawQuery || "");

  // Vérifie si une vidéo YouTube est intégrable (oEmbed).
  if (path === "yt") {
    const v = params.get("v");
    let ok = true;
    if (v) {
      try {
        const oe = "https://www.youtube.com/oembed?format=json&url=" +
          encodeURIComponent("https://www.youtube.com/watch?v=" + v);
        const r = await fetch(oe, { headers: { "User-Agent": "devine-le-film/1.0" } });
        ok = r.status === 200;
      } catch (e) { ok = true; }
    }
    return json(200, { ok });
  }

  const key = process.env.TMDB_API_KEY;
  if (!key) return json(503, { error: "TMDB_API_KEY manquante (variable d'environnement Netlify)" });
  params.delete("api_key");
  params.set("api_key", key);

  const url = `${TMDB}/${path}?${params.toString()}`;
  try {
    const r = await fetch(url, {
      headers: { "User-Agent": "devine-le-film/1.0", Accept: "application/json" },
    });
    const body = await r.text();
    return {
      statusCode: r.status,
      headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
      body,
    };
  } catch (e) {
    return json(502, { error: String(e) });
  }
};
