# YoRHa Software brand kit

Everything that makes a YoRHa Software project look like one: the logo, colours, type, README layout and installer layout. Use it for every new app so they all read and install the same way.

## Logo

| File | Use |
|---|---|
| `assets/logo.svg` | The "yorha SOFTWARE" wordmark (outlines traced from the original artwork) |
| `assets/mark.svg` | The star-in-a-circle from the "o": small sizes, avatars, watermarks |

Ink (`#1F1E1C`) on light backgrounds, paper (`#F2F1EC`) on dark ones. Don't recolour it, stretch it or add effects.

## Colour

| Token | Hex | Use |
|---|---|---|
| paper | `#F2F1EC` | Background |
| paper-mid | `#E8E5DC` | Muted surfaces, table headers, watermark |
| paper-warm | `#D6D3CA` | Disabled |
| hairline | `#D9D6CC` | Thin rules and borders on paper |
| ink | `#1F1E1C` | Text, hero, footer |
| ink-deep | `#14140F` | Dark background, hero bottom, footer |
| night-raised | `#2A2925` | Raised surfaces in dark mode |
| mute | `#6E6D66` | Captions and secondary text (passes contrast on paper) |
| steel | `#505050` | Secondary borders on dark |
| gold | `#E0A23B` | Brand accent: rules, highlights. Not for text on paper |
| gold-soft / tint / deep / mute | `#F8D090` / `#FAEBCD` / `#886000` / `#C9982C` | Highlight, warm callout, gold text on paper, badge border |
| blue | `#3B4FD2` | AI, code, build |
| blue-soft / tint / deep | `#A0B8F8` / `#E0E5FA` / `#202880` | Code syntax, info callout, hover |
| coral | `#E2664C` | Errors and warnings. Not for text on paper |
| coral-soft / tint / deep | `#F8A088` / `#F8D5C5` / `#B04028` | Soft highlight, warning callout, critical text |
| moss / tint / deep | `#4F8A5B` / `#DCE9DC` / `#2F5E3A` | Success |

## Type

Only two typefaces, both under the SIL Open Font License (`fonts/`):

- **Inter** for English. Labels are Inter SemiBold in capitals with wide letter spacing: `DESKTOP  ·  WEB  ·  MOBILE`.
- **Vazirmatn** for Persian.

## App icons

Every app icon follows one style, the YoRHa Software mascot: a flat rounded square (128-unit grid, corner radius 29) in the app's own colour, with the app's object drawn as one bold ink shape (`#1F1E1C`) that wears the YoRHa face from the logo (cream `#FFF9E9` eyes and smile). No gradients, no words.

| App | Colour | Object |
|---|---|---|
| RoozPod | `#FFCA29` | sun |
| YoRHa FM | `#FF602C` | radio |
| Yorify | `#1DB954` | headphones |
| CatPod | `#B51F32` | cat with a pulse line |
| PodBox | `#FF85AD` | notebook |
| Yorget | `#AD91FF` | open box |
| WebPod (extension) | `#70ACFF` | puzzle piece |

The SVG sources are in `icons/svg/`: `original/` (colour, used for app icons, cards and banners) and `minimal/` (the same drawing on paper `#DFDED8`, for places that need a quieter icon). `icons/svg/yorha-software-light.svg` and `-dark.svg` are the face mark on its own. Export each original as a 1024 px PNG in `icons/<app>.png`:

```sh
rsvg-convert -w 1024 -h 1024 icons/svg/original/<app>.svg -o icons/<app>.png
```

A new app gets a colour no other app uses and an object for what it does, drawn in the same way.

## Generating artwork

```sh
python -m pip install fonttools uharfbuzz pillow
python make.py out   # needs rsvg-convert (librsvg)
```

Add the new app to `APPS` in `make.py` (name, tagline, Persian tagline, platforms, icon). Set `extension=True` for WebPod to generate the source installation badge and skip desktop installer art. The generator produces the following files as applicable.

- `banner-light.svg`, `banner-dark.svg`: README header (text is converted to outlines)
- `badge-*.svg`: README badges
- `profile/card-<app>-*.svg`: project cards for the profile page
- `social-preview.png`: Settings → General → Social preview
- `installer-sidebar.bmp`, `installer-header.bmp`: Windows (NSIS) installer
- `installer-background.png`, `installer-background-dark.png`: macOS installer

`shared/CLAUDE.md` is the starting `CLAUDE.md` for a new project: copy it to the project's root, fill in its "This project" section and keep the YoRHa Software rules as they are.

`readme_parts.py` holds the shared README blocks (header, download table, installation notice, contributors, footer), and `shared/github/` the community files (CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, issue forms, pull request and release templates).

## Installer layout

Every desktop app installs into a **YoRHa Software** folder, so people find all our apps in one place:

| | Windows | macOS | Linux |
|---|---|---|---|
| Installer | NSIS `.exe` (`shared/installer.nsi`, asks for administrator rights) | `.pkg` (`shared/macos-pkg.sh`) | `.deb` and AppImage |
| Location | `C:\Program Files\YoRHa Software\<App>` (all users) | `/Applications/YoRHa Software/<App>.app` | `/opt/yorha-software/<app>` |
| Menu | Start → YoRHa Software | Launchpad | Applications |
| File names | `<App>-Windows-Setup.exe` | `<App>-macOS.pkg` | `<App>-Linux-amd64.deb`, `<App>-Linux-x86_64.AppImage` |

Installers are in English, with the pages Welcome → Folder → Install → Finish and publisher **YoRHa Software**. When updating, an open app is closed (after asking, on Windows) and the installed copy is removed with its own uninstaller first; settings stay. The Windows uninstaller looks the same (Welcome → what to remove → Uninstall → Finish) and deletes the person's data only if they choose to. Start from `shared/installer.nsi` (Windows) and `shared/macos-pkg.sh` (macOS). On Windows they ask for administrator rights before copying anything and start the app afterwards as the signed-in user. Releases include `SHA256SUMS.txt`, and each version's notes live in their own file, `docs/releases/<tag>.md` (`shared/release_notes.sh` puts them in the release template). Builds aren't code-signed, so each README carries the shared installation notice explaining the Windows and macOS warnings.

## Persian text on GitHub

GitHub sets each paragraph's direction from its first letter, so a Persian line that starts with a Latin word, a number or Markdown markup is shown left to right. `rtl.py` puts a right-to-left mark (U+200F) at the start of every Persian line, after the Markdown markers; run it on every Markdown file with Persian text, and run `rtl.py --check` in CI.

```sh
python rtl.py README.md docs/releases/*.md
```
