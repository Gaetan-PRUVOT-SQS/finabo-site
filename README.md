# Finabo website

Privacy policy and support pages for the Finabo iPhone app, in English, French, German, Italian and Spanish.

Plain HTML and CSS, no build step. Preview locally:

```sh
python3 -m http.server 4173
```

Check the links and translations:

```sh
python3 -m unittest discover -s tests
```

Each page lives at `<language>/privacy/` or `<language>/support/`.
