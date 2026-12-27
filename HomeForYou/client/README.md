# HomeForYou client

The React and TypeScript frontend. The [main README](../../README.md) explains how to run the whole app.

| Command | What it does |
|---|---|
| `npm run dev` | Starts the dev server on <http://localhost:5173> |
| `npm run lint` | Runs ESLint |
| `npm run build` | Checks the types and builds into `dist/` |

It expects the API on `http://localhost:8000`. To change that, copy `.env.example` to `.env` and set `VITE_API_URL`.
