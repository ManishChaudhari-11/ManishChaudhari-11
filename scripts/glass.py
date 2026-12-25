"""Physically inspired glass, rendered with numpy.

A colorful field sits behind every picture. Each piece of glass bends that field near its
edges, blurs it inside, splits it slightly into colors, and catches light along its rim.
"""
import base64
import io

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

S = 1.5  # render scale


def hexes(*colors):
    return np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for c in colors], np.float32)


FIELD = {
    "dark": hexes("#2238F0", "#7A25F0", "#E0248C", "#FF5A3C", "#FF8A4A", "#12B8A6", "#1080F5", "#2238F0"),
    "light": hexes("#5B93FF", "#A57BFF", "#FF7DB6", "#FF9C7C", "#FFC46E", "#5FDCC8", "#5DB8FF", "#5B93FF"),
}


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def field(theme, w, h, phase=0.0, at=(0.0, 0.0)):
    """Overlapping sheets of colored light. `at` picks a different part of the same endless sheet."""
    y, x = np.mgrid[0:round(h * S), 0:round(w * S)].astype(np.float32)
    x, y = x / S / 900 + at[0], y / S / 900 + at[1]
    t = 2 * np.pi * phase
    u = x + .20 * np.sin(2.3 * y + 1.1 * x + .5 * np.sin(t)) + .06 * np.sin(5.1 * y - 2.0 * x - .6 * np.sin(t))
    v = y + .26 * np.sin(1.7 * x + .7 + .5 * np.cos(t)) + .05 * np.sin(4.3 * x + 3.1 * y + .6 * np.cos(t))
    run = 1.25 * u + 1.9 * v + .05 * np.sin(t)
    part = run % 1
    edge = np.clip(part * 90, 0, 1) * np.clip((1 - part) * 14, 0, 1) ** .5
    hue = (.36 * u + .30 * v + .16 * np.floor(run) + .10 * part + .02) % 1 * 7
    i = np.minimum(hue.astype(int), 6)
    f = smooth(0, 1, hue - i)[..., None]
    pal = FIELD[theme]
    col = pal[i] * (1 - f) + pal[i + 1] * f
    if theme == "dark":
        shade = .34 + .66 * (part ** 1.3) * edge + .10 * (1 - edge)
        col = col + .16 * (part ** 6 * edge)[..., None]
    else:
        shade = .90 + .10 * part * edge
        col = col + .42 * (part ** 3 * edge)[..., None] * (1 - col)
    out = np.clip(col * shade[..., None], 0, 1)
    return np.stack([nd.gaussian_filter(out[..., c], .6 * S) for c in range(3)], -1)


def rounded(w, h, x, y, rw, rh, r):
    """Distance inside a rounded rectangle, in picture pixels. Negative outside."""
    py, px = np.mgrid[0:round(h * S), 0:round(w * S)].astype(np.float32)
    px, py = px / S - (x + rw / 2), py / S - (y + rh / 2)
    qx, qy = np.abs(px) - rw / 2 + r, np.abs(py) - rh / 2 + r
    return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)


def outline_distance(w, h, contours):
    """Distance inside filled outlines (overlapping contours add up, opposite ones cut holes)."""
    k = 2
    wind = np.zeros((round(h * S) * k, round(w * S) * k), np.int8)
    for poly in contours:
        layer = Image.new("1", wind.shape[::-1])
        ImageDraw.Draw(layer).polygon([(a * S * k, b * S * k) for a, b in poly], fill=1)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
        wind += np.asarray(layer).astype(np.int8) * (1 if area > 0 else -1)
    solid = wind != 0
    # outlines that cross themselves leave pinholes: fill anything too small to be a real counter
    hole, count = nd.label(~solid)
    if count > 1:
        area = np.bincount(hole.ravel())
        solid |= (area < (9 * S * k) ** 2)[hole] & (hole > 0)
    d = nd.distance_transform_edt(solid) - nd.distance_transform_edt(~solid)
    d = d.reshape(round(h * S), k, round(w * S), k).mean((1, 3)) / k / S
    return d.astype(np.float32)


def glass(img, d, band=22, bend=26, blur=9, tint=.12, white=1.0, rim=1.0, shadow=.35, lift=14, theme="dark", split=.10, soften=0.0):
    """Lay one piece of glass, given by its inside distance, on top of a picture."""
    d = d if not soften else nd.gaussian_filter(d, soften * S)
    a = np.clip(d * S + .5, 0, 1)
    box = np.argwhere(a > 0)
    if not len(box):
        return img
    pad = int(lift * 5 * S)
    y0, x0 = np.maximum(box.min(0) - pad, 0)
    y1, x1 = box.max(0) + pad
    cut = np.s_[y0:y1, x0:x1]
    full, img, d, a = img.copy(), img[cut], d[cut], a[cut]
    # soft shadow, only outside the glass
    sh = nd.shift(nd.gaussian_filter(a, lift * S), (lift * .75 * S, 0), order=1)
    near = nd.shift(nd.gaussian_filter(a, 2.2 * S), (1.6 * S, 0), order=1)
    dark = (shadow * sh + shadow * .45 * near)[..., None]
    under = img * (1 - dark * (np.array([.55, .52, .30]) if theme == "light" else 1.0))
    # refraction: rays near the edge lean toward the middle, more for blue than for red
    ds = nd.gaussian_filter(d, min(2.6, band * .16) * S)
    gy, gx = np.gradient(ds)
    n = np.maximum(np.hypot(gx, gy), 1e-4)
    gx, gy = gx / n, gy / n
    u = np.clip(d / band, 0, 1)
    slope = (1 - u) ** 2.4
    soft = np.stack([nd.gaussian_filter(img[..., c], blur * S) for c in range(3)], -1) if blur else img
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
    out = np.empty_like(img)
    for c, k in enumerate((1 - split, 1, 1 + split)):
        m = slope * bend * S * k
        at = [yy + gy * m, xx + gx * m]
        clear = nd.map_coordinates(img[..., c], at, order=1, mode="nearest")
        out[..., c] = clear * slope + nd.map_coordinates(soft[..., c], at, order=1, mode="nearest") * (1 - slope) if blur else clear
    out = out * (1.06 if theme == "dark" else 1.02)
    out = out * (1 - tint) + white * tint
    # light from the upper left, and its echo at the lower right
    facing = (-gx * -.55 + -gy * -.83)
    line = np.exp(-((d - .9) / 1.05) ** 2)
    glow = np.exp(-np.maximum(d, 0) / (band * .30))
    hi = np.maximum(facing, 0) ** 1.5
    lo = np.maximum(-facing, 0) ** 2.0
    light = rim * (line * (.20 + .95 * hi + .62 * lo) + glow * (.22 * hi + .13 * lo))
    core = rim * .10 * np.exp(-((d - band * .62) / (band * .22)) ** 2) * lo
    out = out + (light + core)[..., None] * (1 - out * .35)
    if theme == "light":
        out = out - (np.exp(-((d - 2.6) / 1.6) ** 2) * .10 * (1 - hi))[..., None] * np.array([1, .95, .7])
    full[cut] = under * (1 - a[..., None]) + np.clip(out, 0, 1) * a[..., None]
    return full


def uri(img, w, h, quality=86):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
    raw = io.BytesIO()
    im.save(raw, "JPEG", quality=quality, subsampling=0, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(raw.getvalue()).decode()
