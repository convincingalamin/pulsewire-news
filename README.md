# PulseWire

A free, responsive news briefing site with original magazine-style artwork. It collects RSS headlines and links readers to the publisher. No paid API or package installation is required.

## Run locally

Install Python 3, then run from this folder:

    python update_news.py
    python -m http.server 8000

Open http://localhost:8000. Internet access is needed for RSS updates. If all feeds fail, the previous news file is preserved. The included preview is labeled Demo edition until a successful update.

## Free hosting and automatic updates

1. Create a public GitHub repository and upload this project, including the .github folder, to its main branch.
2. In repository Settings → Pages → Build and deployment, choose GitHub Actions.
3. Open Actions → Publish news → Run workflow. The workflow publishes to GitHub Pages and runs every three hours on the default branch. Scheduled runs can be delayed or disabled by GitHub.
4. Check the workflow run and open the Pages URL shown in the deployment environment.

The workflow fetches fresh headlines on each run. Generated news.json is deployed with the site and is not committed back to the repository. The site checks its deployed file every five minutes. If all feeds fail, deployment fails and the previous site remains available.

## Editorial and rights

This is automated RSS aggregation and category interleaving, with no generative AI service. It publishes titles, source names and links only. It does not verify facts or measure actual popularity. Review publisher feed terms before public or commercial use. BBC indicates business use may require permission and a fee. Replace the feeds in update_news.py with sources you have permission to use. Check sources periodically for accuracy and availability.

## Customize

Edit the name in index.html, colors in style.css, and the FEEDS list in update_news.py. The original globe illustration can be regenerated with python make_globe.py. Category filters and headline search work entirely in the browser.
