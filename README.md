# Pathspec Community Themes

Community-contributed terminal themes for **Pathspec** (iOS & Android).

## Installing Themes in Pathspec

1. Open the **Terminal** in Pathspec.
2. Tap the **Palette** icon in the top bar.
3. Open **Community Themes** and tap **Install** on any theme.

## Contributing a Theme

1. Fork this repository.
2. Add a single JSON file at `themes/<your-theme-id>.json` (filename must match `id`).
3. Test it locally in Pathspec using **Terminal → Palette → Import Theme JSON**.
4. Open a Pull Request — GitHub Actions will automatically validate the JSON schema, hex colors, and WCAG contrast ratio (`>= 4.5:1`).
5. Once merged into `main`, `themes/index.json` is rebuilt automatically and your theme appears in Pathspec.

> Do not edit `themes/index.json` manually; it is generated automatically on merge.
