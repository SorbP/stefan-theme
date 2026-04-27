# Stefan's Blue Yellow Colorblind Theme

A deuteranopia-optimized color theme for terminal, KDE Plasma and VS Code.

Mathematically calculated for L+S cone perception (missing M-cones).
All colors are strictly on the blue-yellow axis.

## Color Palette

| Color | Hex | Role |
|-------|-----|------|
| Pure blue | `#0078FA` | Active / commands |
| Medium blue | `#5599EE` | Positive / info |
| Steel blue | `#4682A0` | Secondary / dimmed |
| Light blue | `#A0C8FA` | URL / links |
| Gold | `#DCBE46` | Warning |
| Bright yellow | `#FAFA46` | Alert / cursor |
| Orange | `#D25A00` | Error / negative |
| Amber | `#FFAA00` | Complement accent |

## Files

- `kitty/stefan.conf` — Kitty terminal theme
- `kde/StefanBlueYellow.colors` — KDE Plasma color scheme
- `vscode/` — VS Code extension (copy to `~/.vscode/extensions/sorbp.stefan-theme-1.0.0/`)
- `deutan_blueyellow.html` — Palette reference and documentation
- `gen_deutan_palette.py` — Python script that generated the palette

## Installation

### Kitty
Copy `kitty/stefan.conf` to `~/.config/kitty/themes/` and add to `kitty.conf`:
```
include themes/stefan.conf
```

### KDE Plasma
Copy `kde/StefanBlueYellow.colors` to `~/.local/share/color-schemes/`
Then: System Settings → Appearance → Colors → Stefan's Blue Yellow Colorblind Theme

### VS Code
Copy the `vscode/` folder to `~/.vscode/extensions/sorbp.stefan-theme-1.0.0/`
Then: Ctrl+K Ctrl+T → Stefan's Blue Yellow Colorblind Theme
