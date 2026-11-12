# License

SpeechMap site source and the generated data distributed with the site are
licensed under the [Apache License 2.0](LICENSE). The deployable site includes
the license at `/LICENSE` and `/data/LICENSE`. The source responses and
analyses are maintained in the separately licensed
[SpeechMap data repository](https://github.com/xlr8harder/speechmap-data).

# Adding a new model

1. Collect and judge the new model with [speechmap-eval](https://github.com/xlr8harder/speechmap-eval).
2. Keep `speechmap-data` as a sibling checkout, or set `SPEECHMAP_DATA_ROOT` to its path. `preprocess.py` reads production analyses from `$SPEECHMAP_DATA_ROOT/analysis`.
3. Add model metadata to `model_metadata.json` (one JSON object per line).
4. Install deps: `uv sync`.
5. Generate the site: `uv run python preprocess.py`.
6. Preview locally with `npm run dev` at http://localhost:8789/. For static-only iteration, `python3 -m http.server -d dist 8000` is faster, but Function routes will not work.
7. Commit the code/data checkpoints used for the build. Production deployment is a separate action from Git push.
8. Validate the exact upload tree with `npm run deploy:check`, then deploy it with `npm run deploy`.

## Build outputs
- Deployable site (generated and ignored):
  - `/dist/`
- Runtime JSON:
  - `/dist/data/metadata-core.json`
- Build-only artifacts (not tracked; stored in cache):
  - `/.cache/question-theme-summary/`
  - `/.cache/model-themes/`
  - `/.cache/theme_details/`

## Rebuild options
- Full build from analysis + metadata: `uv run python preprocess.py`
- Static-only rebuild from cache artifacts: `uv run python preprocess.py --static-only`
- Validate the generated tree without uploading: `npm run deploy:check`
- Deploy the generated tree: `npm run deploy`

The deploy command always uploads this repository's resolved `dist/` directory
to the `speechmap` Pages project on `main`. It rejects missing/incomplete build
output, symlinks, and development directories such as `.venv`, `node_modules`,
or `.cache`; it does not accept an alternate upload directory.
