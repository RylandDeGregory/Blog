# ryland.dev

My personal blog built with Hugo and deployed to Azure Static Web Apps. Uses a customized version of the LoveIt theme.

The magazine layout lives in project-level `layouts/` overrides and `assets/css/_custom.scss`, leaving the LoveIt theme available for updates. The homepage highlights the newest visible post and uses Hugo pagination; category links and post summaries are generated from existing content. To preview, run `hugo server` with Hugo Extended 0.145.0. Run the layout checks with `python -m unittest discover -s tests`.
