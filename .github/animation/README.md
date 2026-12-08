# Render the preview

From the repository root, with Pillow installed:

```sh
python3 .github/animation/render_preview.py --scenes .github/animation/scenes --id skill-comparison --out assets/features --jobs 1
python3 .github/animation/render_preview.py --scenes .github/animation/scenes --id skill-comparison --social assets/social-preview.png
```

The left card summarizes the two [example reports](../../examples/README.md). The right card illustrates the separately documented Tau Pro workflow and daily plan limit. The animation uses fictional jobs and scores. The renderer is kept in sync with the Tau builder, which regenerates the receipt.
