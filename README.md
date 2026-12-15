# REACH Brazil Climate Exposure & STELLA Input Explorer — hosted review edition

This package preserves the V01 scientific engine, real climate data, plots and three matrix exports. It is **not** a GitHub Pages site: the interface requires a Python server. Original archives are split into 20 MiB parts and reconstructed with SHA-256 verification by `restore_data.py`. Do not commit reconstructed archives.

## Private review deployment
1. Obtain project permission for third-party hosting. Create an empty **private** repository named `REACH-Brazil-Climate-Dashboard` in GitHub. Upload extracted files with Git (not the enclosing ZIP).
2. At https://dashboard.render.com/ create a Web Service from the private repository, runtime Python, build `pip install -r requirements.txt`, start `python cloud_start.py`. Choose the Free plan for evaluation if available. Add environment variables `DASHBOARD_USER=reach`, `DASHBOARD_PASSWORD` (unique random password at least 16 characters), and `PYTHON_VERSION=3.12.8`. Set health check path `/healthz`. Alternatively use the included Blueprint `render.yaml`.
3. Once deployed, open the assigned HTTPS URL, sign in and test plots and all three matrix exports. Share the URL and credentials separately only with authorised reviewers. Do not put secrets in Git. Basic authentication is a small-team review safeguard, not institutional SSO; use only through the host's HTTPS endpoint. Review LSHTM/REACH data governance and third-party terms before publishing.
4. Hosted model XML upload is intentionally disabled. Keep Carine's model files local; use the original V01 local app or `bind_stella.py`.

Free hosting may sleep and may have insufficient resources for long series/large tables. No external deployment or Windows/browser testing was performed. If resource limits occur, reduce the selected time window or use approved higher-memory hosting. Existing scientific limitations remain (rainfall proxies rather than verified inundation, uncalibrated impacts, model mapping not completed).

## Local use
Run `python restore_data.py` and then `python app.py` after installing requirements; Windows users can double-click `START_DASHBOARD.bat`. See `README.txt` for methods, limitations and STELLA binding workflow. No climate data are recalculated by the packaging step.
