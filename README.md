# Bot Traffic Simulator — Safe Render Backend

This starter backend provides:
- `/health` for deployment health checks.
- `/check-target` for a single, owner-configured HTTP(S) reachability check.
- API-key protection and a small rate limit.

It deliberately does **not** provide proxy rotation, botnet/device-farm traffic,
ad-impression generation, or arbitrary URL scanning.

## Deploy to Render

1. Upload these files to a GitHub repository.
2. In Render, choose **New + → Blueprint** and connect that repository.
3. Render reads `render.yaml`.
4. In the service's Environment settings, set:
   - `TARGET_URL`: only a website/API you own or are authorized to test.
   - `ALLOWED_ORIGIN`: your Blogger origin, e.g. `https://yourblog.blogspot.com`
     (or your custom domain). Do not include a path.
5. Keep the generated `API_KEY` secret. Do not put it in public Blogger HTML.
6. Deploy and open `https://YOUR-SERVICE.onrender.com/health`.

## Important

A browser-only Blogger page cannot safely keep a secret API key. For a public
Blogger dashboard, add a server-side authenticated user flow before exposing
`/check-target`; do not put the API key in page JavaScript.
