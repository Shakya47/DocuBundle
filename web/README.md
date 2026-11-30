# Web interface

The `web/` directory contains DocuBundle's optional React interface, built with Vite. The Python CLI and MCP server do not depend on it.

## Local development

```bash
npm ci
npm run dev
```

Create a production build with:

```bash
npm run build
```

The interface uses the static source list in `src/data/docs.json`; it is separate from the Python export pipeline.
