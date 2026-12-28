# Pathspec Community Themes

Community-contributed terminal themes for **Pathspec** (iOS & Android).

## Installing Themes in Pathspec

1. Open the **Terminal** in Pathspec.
2. Tap the **Palette** icon in the top header bar.
3. Open **Browse Community Themes** (filter by Dark/Light, background color, or search).
4. Tap any theme's thumbnail to open a full-size preview, tap 👍 to upvote via GitHub Reactions, and tap **Install** to save it offline and assign it to that connection.

---

## Contributing a Theme

1. Fork this repository.
2. Add a single JSON file at `themes/<your-theme-id>.json` (filename **must** match the `id` field).
3. Test your JSON live in Pathspec first using **Terminal → Palette → Import Theme JSON** (file or paste).
4. Open a Pull Request — GitHub Actions automatically validates your JSON schema, hex colors, and WCAG readability contrast (`>= 4.5:1`).
5. Once merged into `main`, the catalog workflow automatically rebuilds `themes/index.json` on the `catalog` branch and creates a `theme-rating` issue for community upvotes.

> Do not edit `themes/index.json` manually; it is generated automatically on merge.

---

## Theme JSON Schema Reference

### Minimal Example (6 Required Colors)

The `ansi` array is **optional** — if omitted, Pathspec supplies crisp dark or light ANSI defaults based on `appearance`.

```json
{
  "schemaVersion": 1,
  "id": "my-theme",
  "name": "My Theme",
  "author": "your-github-username",
  "appearance": "dark",
  "background": "#14171F",
  "foreground": "#E6EBF5",
  "cursor": "#6BD9FF",
  "selection": "#2E3A4F",
  "surface": "#1C1F28",
  "accent": "#6BB7FA"
}
```

### Core Fields

| Field | Required | Format / Rules | What It Controls |
| --- | --- | --- | --- |
| `schemaVersion` | Yes | Integer `1` | Schema version (must be `1`) |
| `id` | Yes | `a-z`, `0-9`, `-`, `_` (1–64 chars) | Unique ID; must match filename `themes/<id>.json` and not collide with built-in IDs (`default`, `dracula`, `nord`, `solarized-dark`, `monokai`, `retro-amber`, `paper-light`) |
| `name` | Yes | String (1–64 chars) | Display name shown in the Themes gallery |
| `author` | Yes | String (1–64 chars) | Creator name or GitHub handle |
| `appearance` | Yes | `"dark"` or `"light"` | Controls header text/pill contrast, scroll indicator, and default ANSI fallback |
| `background` | Yes | `#RRGGBB` | Main terminal canvas background |
| `foreground` | Yes | `#RRGGBB` | Default terminal text color (must have **>= 4.5:1** WCAG contrast against `background`) |
| `surface` | Yes | `#RRGGBB` | Top terminal header bar and Android command input field |
| `accent` | Yes | `#RRGGBB` | Branch pill, prompt accents, and active highlights |
| `cursor` | Yes | `#RRGGBB` | Terminal cursor block color |
| `selection` | Yes | `#RRGGBB` | Highlighted / selected text background |
| `ansi` | No | Array of **16** `#RRGGBB` strings | Custom 16-color xterm / VT100 ANSI palette (see order below) |

### Optional 16-Color `ansi` Array Order (`0`–`15`)

If you include `"ansi"`, it must contain **exactly 16** `#RRGGBB` hex colors in standard xterm order:

| Index | ANSI Name | Typical Terminal Usage |
| --- | --- | --- |
| `0` | Black | Darkest tone / background accents |
| `1` | Red | Diff deletions (`-`), errors, failing checks |
| `2` | Green | Diff additions (`+`), prompt repo name, success |
| `3` | Yellow | Modified files, warnings, notices |
| `4` | Blue | Directories, links, info |
| `5` | Magenta | Branches, tags, special symbols |
| `6` | Cyan | Paths, secondary highlights |
| `7` | White | Standard light text |
| `8` | Bright Black | Muted text, comments, secondary metadata |
| `9` | Bright Red | Highlighted errors / deletions |
| `10` | Bright Green | Highlighted additions / success |
| `11` | Bright Yellow | Highlighted warnings |
| `12` | Bright Blue | Highlighted directories / links |
| `13` | Bright Magenta | Highlighted tags / symbols |
| `14` | Bright Cyan | Highlighted paths |
| `15` | Bright White | Brightest text / bold foreground |

### Automated Validation Rules

Every Pull Request is checked by `scripts/validate_and_index.py`:
- Valid UTF-8 JSON object under **8 KB**
- Strict key allowlist (unknown keys are rejected)
- Every color must be a 6-digit `#RRGGBB` hex string
- `background` vs `foreground` WCAG contrast ratio must be **>= 4.5:1**
- `id` must be unique, match `<id>.json`, and not conflict with built-in themes
