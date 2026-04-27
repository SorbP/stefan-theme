#!/usr/bin/env python3
"""
Blå-gul deuteranopi-palett.
Strikt RGB-constraint: färger måste vara antingen tydligt BLÅ eller tydligt VARM.
"""
import math

BG_LUM = 0.012

def lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def rgb_to_ls(r, g, b):
    rl, gl, bl = lin(r), lin(g), lin(b)
    L = max(0.0, 0.4002*rl + 0.7076*gl - 0.0808*bl)
    S = max(0.0, 0.9182*bl)
    return L, S

def lum(r, g, b):
    return 0.2126*lin(r) + 0.7152*lin(g) + 0.0722*lin(b)

def contrast(r, g, b):
    l = lum(r, g, b)
    return (max(l, BG_LUM) + 0.05) / (min(l, BG_LUM) + 0.05)

def dist(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

def min_dist_to_set(ls, ls_set):
    return min(dist(ls, s) for s in ls_set)

def global_min_dist(palette):
    ls = [rgb_to_ls(r, g, b) for r, g, b in palette]
    return min(dist(ls[i], ls[j]) for i in range(len(ls)) for j in range(i+1, len(ls)))

# Strikt blå: blå-kanalen dominerar, lite rött och grönt
def is_blue(r, g, b):
    return b > 100 and b > r * 1.5 and b > g * 1.2

# Strikt varm: RÖTT dominerar (inte grön), lite blå — gul/orange/röd
def is_warm(r, g, b):
    return b < 80 and r > 100 and r >= g * 0.75 and (r + g) > b * 3

step = 10
warm_pool = []
blue_pool = []

for r in range(0, 256, step):
    for g in range(0, 256, step):
        for b in range(0, 256, step):
            if contrast(r, g, b) < 4.0:
                continue
            if is_warm(r, g, b):
                warm_pool.append((r, g, b))
            elif is_blue(r, g, b):
                blue_pool.append((r, g, b))

print(f"Varma: {len(warm_pool)}, Blå: {len(blue_pool)}")

# Välj 3 varma + 3 blå maximalt separerade i LS-rummet
def pick_n_max_spread(pool, n):
    ls_pool = [(r, g, b, *rgb_to_ls(r, g, b)) for r, g, b in pool]
    # Start med mest extrema (max och min L eller S)
    ls_pool.sort(key=lambda c: c[3] + c[4])
    selected = [ls_pool[0], ls_pool[-1]]
    while len(selected) < n:
        best = max(
            (c for c in ls_pool if c not in selected),
            key=lambda c: min_dist_to_set((c[3], c[4]), [(s[3], s[4]) for s in selected])
        )
        selected.append(best)
    return [(c[0], c[1], c[2]) for c in selected]

warm_3 = pick_n_max_spread(warm_pool, 3)
blue_3 = pick_n_max_spread(blue_pool, 3)

# Sortera varma på luminans (mörk→ljus), blå på S (lite→mycket blå)
warm_3.sort(key=lambda c: lum(*c))
blue_3.sort(key=lambda c: rgb_to_ls(*c)[1])

# ANSI-mappning med semantik:
# 1=mörk varm (error/red), 2=mörk blå (info), 3=ljus varm (yellow/warning),
# 4=mid blå (blue), 5=mid varm (orange accent), 6=ljus blå (cyan)
palette = [
    (0x1C, 0x1C, 0x1C),   # 0 Black
    warm_3[0],              # 1 Red    – mörkast varm
    blue_3[0],              # 2 Green  – mörkast blå (omdefinierat)
    warm_3[2],              # 3 Yellow – ljusast varm
    blue_3[1],              # 4 Blue   – mellans blå
    warm_3[1],              # 5 Magenta– mellans varm
    blue_3[2],              # 6 Cyan   – ljusast blå
    (0xFF, 0xFF, 0xFF),    # 7 White
]

# Iterativ förbättring
pools = [None, warm_pool, blue_pool, warm_pool, blue_pool, warm_pool, blue_pool, None]
for _ in range(10):
    improved = False
    for i in range(1, 7):
        if pools[i] is None:
            continue
        best_d = global_min_dist(palette)
        for candidate in pools[i]:
            trial = palette[:]
            trial[i] = candidate
            d = global_min_dist(trial)
            if d > best_d + 1e-6:
                palette[i] = candidate
                best_d = d
                improved = True
    if not improved:
        break

ansi = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"]
hex_c = [f"#{c[0]:02X}{c[1]:02X}{c[2]:02X}" for c in palette]
ls_all = [rgb_to_ls(*c) for c in palette]

print("\n=== Blå-Gul palett — deuteranopi ===\n")
print(f"{'#':>2}  {'ANSI':>8}  {'Hex':>8}  {'L':>6}  {'S':>6}  {'Kontrast':>8}")
print("-" * 55)
for i in range(8):
    r, g, b = palette[i]
    L, S = ls_all[i]
    cr = contrast(r, g, b)
    char = "BLÅ" if S > 0.3 else ("VARM" if L > 0.15 else "MÖK")
    print(f"{i:>2}  {ansi[i]:>8}  {hex_c[i]}  {L:.3f}  {S:.3f}  {cr:>6.1f}:1  {char}")

min_d = global_min_dist(palette)
print(f"\nMinsta perceptuella avstånd: {min_d:.4f}")

# HTML
pair_html = ""
for i in range(8):
    for j in range(i+1, 8):
        d = dist(ls_all[i], ls_all[j])
        warn = " ← NÄRA" if d < 0.2 else ""
        pair_html += f'<div class="plbl">{i}:{ansi[i]} vs {j}:{ansi[j]} — avstånd {d:.3f}{warn}</div>\n'
        pair_html += f'<div class="pair"><div class="ph" style="background:{hex_c[i]}"></div><div class="ph" style="background:{hex_c[j]}"></div></div>\n'

demo_colors = [hex_c[3], hex_c[1], hex_c[6], hex_c[4], hex_c[2], hex_c[5]]

html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Blå-Gul palett</title>
<style>
  body{{background:#1C1C1C;font-family:monospace;padding:40px;color:#F2F2F2}}
  h1{{color:{hex_c[3]}}} h2{{color:{hex_c[6]};margin-top:36px}}
  .grid{{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}}
  .sw{{width:115px}}
  .bl{{height:100px;border-radius:6px 6px 0 0}}
  .lb{{background:#2a2a2a;padding:8px;border-radius:0 0 6px 6px;font-size:11px;color:#aaa}}
  .pair{{display:flex;margin:6px 0;border-radius:6px;overflow:hidden;height:50px}}
  .ph{{flex:1}}
  .plbl{{color:#666;font-size:11px;margin-top:10px;margin-bottom:2px}}
  .demo{{background:#111;padding:20px;border-radius:8px;margin:20px 0;font-size:14px;line-height:2}}
</style></head><body>
<h1>Blå-Gul palett — deuteranopi-optimal</h1>
<p style="color:#888">Alla färger är antingen tydligt BLÅ eller tydligt VARM/GUL.</p>
<h2>Alla 8 färger</h2>
<div class="grid">"""

for i in range(8):
    r, g, b = palette[i]
    L, S = ls_all[i]
    border = "border:1px solid #444;" if i == 0 else ""
    char = "BLÅ" if S > 0.3 else ("VARM" if L > 0.15 else "MÖK")
    html += f'<div class="sw"><div class="bl" style="background:{hex_c[i]};{border}"></div><div class="lb">{i}: {ansi[i]}<br>{hex_c[i]}<br>{char} L={L:.2f} S={S:.2f}</div></div>\n'

html += f"""</div>
<h2>Terminaldemonstration</h2>
<div class="demo">
<span style="color:{hex_c[3]}">warning</span>: low battery (15%)<br>
<span style="color:{hex_c[1]}">error</span>: permission denied: /etc/shadow<br>
<span style="color:{hex_c[6]}">✓</span> packages up to date<br>
<span style="color:{hex_c[4]}">$</span> <span style="color:{hex_c[5]}">git</span> diff HEAD<br>
<span style="color:{hex_c[2]}">/home/sorbp/projects</span> <span style="color:{hex_c[6]}">on</span> <span style="color:{hex_c[5]}">main ✓</span><br>
<span style="color:{hex_c[1]}">-</span> removed line<br>
<span style="color:{hex_c[3]}">+</span> added line
</div>
<h2>Alla par sida vid sida</h2>
{pair_html}
</body></html>"""

with open("/home/sorbp/deutan_blueyellow.html", "w") as f:
    f.write(html)

print("\n=== Kitty color config ===")
for i in range(8):
    print(f"color{i}  {hex_c[i]}")
print("# Bright:")
for i in range(8):
    r, g, b = palette[i]
    r2, g2, b2 = min(255, r+45), min(255, g+45), min(255, b+45)
    print(f"color{i+8}  #{r2:02X}{g2:02X}{b2:02X}")
print("\nHTML: ~/deutan_blueyellow.html")
