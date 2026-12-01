# DocuBundle project site

The `web/` directory contains the static project landing page. It uses plain HTML and CSS and has no build step or runtime dependencies.

## Local development

```bash
# Run from the repository root.
python3 -m http.server 8000 --directory web
```

Open `http://localhost:8000` to preview it. GitHub Pages deploys the `web/` directory from the `main` branch through `.github/workflows/pages.yml`. In repository settings, set **Pages → Build and deployment → Source** to **GitHub Actions**.
