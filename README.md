# Zap ! 📺 — Devine la série

Un court extrait, à toi de retrouver la série. Cousin de [Clap !](https://github.com/Dinholu/clap),
mais pour les séries TV. Données [TMDB](https://www.themoviedb.org/) + extraits YouTube.

## Lancer en local

1. Récupère une clé API TMDB (v3 auth) : https://www.themoviedb.org/settings/api
2. Colle-la dans `.env` :
   ```
   TMDB_API_KEY=ta_clef_ici
   ```
3. Lance le serveur (proxy qui garde la clé côté serveur) :
   ```
   python server.py
   ```
4. Ouvre http://localhost:8000

## Déploiement (Netlify)

- Le dépôt se déploie tel quel : fichiers statiques à la racine + une fonction
  serverless `netlify/functions/tmdb.js` qui sert de proxy TMDB.
- Dans Netlify, définir la variable d'environnement **`TMDB_API_KEY`**
  (Site settings → Environment variables). La clé n'est jamais dans le code.

## Comment ça marche

- **Difficultés** (Facile → Expert, + Aléatoire) : jouent sur le nombre minimum
  de votes, les pages de résultats et l'époque de diffusion. Expert pioche
  surtout dans la popularité en pages profondes pour sortir des évidences.
- **Extraits** : uniquement des clips (`Clip`), jamais de bande-annonce,
  teaser ou générique (ils montrent le titre). Les montages/recaps/résumés
  sont filtrés par leur nom. Un masque cache le haut de la vidéo.
- **Indices** (−20 pts chacun) : genre + année, initiale, chaîne, casting.
- **Anti-répétition** : les ~300 dernières séries vues sont mémorisées et
  évitées d'une partie à l'autre.
- La partie en cours est sauvegardée (reprise après rechargement).

Clé TMDB via `.env` en local / variable d'environnement Netlify en prod.
