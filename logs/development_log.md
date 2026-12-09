# Development log

- Inspected Windows tooling and free space. Reviewed the original repository and selected a public dataset with prior scores, attendance and study hours.
- Set up isolated dependency installation, downloaded the publisher dataset and staged reproducible training code.

- Resolved Windows Application Control import failures by pinning working scientific packages, using SQLAlchemy's supported pure-Python build and switching Rollup to its WebAssembly distribution.
- Ran five notebook kernels, compared model candidates, and confirmed the Linear Regression result on 991 held-out cases.
- Fixed a foreign-key ordering bug in demo cleanup and a missing favicon discovered in Playwright.
- Verified launcher process ownership and shutdown, confirmed SQLite persistence, and opened the local dashboard.
- Pushed the preserved history and the full application to the user's new private repository. GitHub Actions completed successfully.
- Deployed the Vite and FastAPI services together on Vercel. A direct-link 404 led to a front-end service rewrite for browser refreshes.
- Generated static entry points for the eight non-root React routes. Verified the hosted links, demo dataset analytics and model-backed prediction with Edge Playwright. Production URL is https://edupredict-ai-blush.vercel.app/.
