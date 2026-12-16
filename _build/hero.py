"""Builds the looping hero banner (animated GIF) for the landing page.
If brand/web/ holds photos (jpg, png or webp) they are used as a slow zoom and crossfade slideshow.
Otherwise original road artwork in the brand colours is drawn."""
import glob, os
from PIL import Image, ImageDraw, ImageFilter

W, H = 1200, 339          # same shape as the 1840 x 520 banner on the page
SS = 2                    # supersampling for smooth edges in the drawn artwork


def photos(root):
    found = []
    for ext in ("jpg", "jpeg", "png", "webp"):
        found += glob.glob(os.path.join(root, "brand", "web", "*." + ext))
    return sorted(set(found))


def _fade_left(img, solid=0.34, clear=0.66):
    """white wash on the left so the headline stays readable"""
    w, h = img.size
    ramp = Image.new("L", (w, 1))
    for x in range(w):
        t = x / (w - 1)
        a = 1.0 if t <= solid else 0.0 if t >= clear else 1 - (t - solid) / (clear - solid)
        ramp.putpixel((x, 0), int(244 * a))
    white = Image.new("RGB", (w, h), (255, 255, 255))
    return Image.composite(white, img, ramp.resize((w, h)))


def _vgrad(w, h, top, bottom):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((w, h))


def road_frames(n=36):
    w, h = W * SS, H * SS
    horizon, vx = int(h * 0.34), int(w * 0.74)

    def edge(y, bottom_x):
        t = (y - horizon) / (h - horizon)
        return vx + (bottom_x - vx) * t

    base = _vgrad(w, h, (255, 252, 226), (255, 241, 150))
    d = ImageDraw.Draw(base)
    # distant ridges and ground
    d.polygon([(0, horizon + 8), (w * 0.52, horizon - 26 * SS), (w * 0.66, horizon + 4), (w * 0.86, horizon - 34 * SS), (w, horizon - 6), (w, horizon + 12), (0, horizon + 12)], fill=(222, 228, 214))
    d.rectangle([0, horizon, w, h], fill=(214, 222, 200))
    left, right = w * 0.40, w * 1.10
    d.polygon([(vx - 5, horizon), (vx + 5, horizon), (right + 40 * SS, h), (left - 40 * SS, h)], fill=(238, 232, 214))
    d.polygon([(vx - 3, horizon), (vx + 3, horizon), (right, h), (left, h)], fill=(78, 84, 94))
    for bx in (left + 26 * SS, right - 26 * SS):
        d.polygon([(vx, horizon), (bx + 5 * SS, h), (bx - 5 * SS, h)], fill=(255, 255, 255))
    frames = []
    for i in range(n):
        img = base.copy()
        d = ImageDraw.Draw(img)
        phase = i / n
        # centre line: dashes travel toward the viewer; depth is exponential so the loop is seamless
        for k in range(-1, 9):
            z0, z1 = (k + phase) / 8, (k + phase + 0.52) / 8
            if z1 <= 0:
                continue
            y0 = horizon + (h - horizon) * max(z0, 0) ** 2.2
            y1 = horizon + (h - horizon) * z1 ** 2.2
            c = (left + right) / 2
            half = lambda y: 1 + 11 * SS * (y - horizon) / (h - horizon)
            d.polygon([(edge(y0, c) - half(y0), y0), (edge(y0, c) + half(y0), y0), (edge(y1, c) + half(y1), y1), (edge(y1, c) - half(y1), y1)], fill=(255, 237, 0))
        # roadside markers
        for k in range(0, 7):
            z = ((k + phase) / 7) ** 2.2
            y = horizon + (h - horizon) * z
            for bx, side in ((left - 70 * SS, -1), (right + 70 * SS, 1)):
                x = edge(y, bx)
                tall, wide = 3 + 62 * SS * z, 1 + 5 * SS * z
                d.rectangle([x - wide, y - tall, x + wide, y], fill=(224, 161, 0))
                d.rectangle([x - wide, y - tall, x + wide, y - tall * 0.72], fill=(11, 74, 106))
        # chevrons from the logo sweeping across the sky
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for k in range(-1, 7):
            ox = int((k + phase) * 150 * SS + w * 0.40)
            ld.line([(ox, 12 * SS), (ox + 46 * SS, 46 * SS), (ox, 80 * SS)], fill=(255, 205, 0, 120), width=13 * SS, joint="curve")
        img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
        frames.append(_fade_left(img.resize((W, H), Image.Resampling.LANCZOS)))
    return frames, 70


# which part of each photo to keep when cropping: (across, down), 0 to 1
FOCUS = {"01-highway": (0.45, 0.60), "02-airport": (0.60, 0.42), "03-plant": (0.50, 0.42), "04-safety": (0.50, 0.96)}


def photo_frames(paths, per=18, fade=5, w=900, h=254):
    """slow zoom and crossfade in the right of the banner, finished with the yellow V edge used on the company site"""
    x0 = int(w * 0.30)
    pw = w - x0

    def shot(item, t):
        im, (fx, fy) = item
        scale = max(pw / im.width, h / im.height) * (1.02 + 0.08 * t)
        box_w, box_h = pw / scale, h / scale
        left, top = (im.width - box_w) * fx, (im.height - box_h) * fy
        # a fractional source box keeps the zoom smooth instead of stepping by whole pixels
        return im.resize((pw, h), Image.Resampling.LANCZOS, box=(left, top, left + box_w, top + box_h))

    ramp = Image.new("L", (pw, 1))
    for x in range(pw):
        t = min(1.0, x / (pw * 0.34))
        ramp.putpixel((x, 0), int(255 * t * t * (3 - 2 * t)))
    ramp = ramp.resize((pw, h))
    # V edge, drawn large and scaled down so the diagonals are smooth
    k = 3
    pts = [(0, h * 0.74 * k), (pw * 0.52 * k, h * 0.955 * k), (pw * k, h * 0.70 * k)]
    under = Image.new("L", (pw * k, h * k), 0)
    ImageDraw.Draw(under).polygon(pts + [(pw * k, h * k), (0, h * k)], fill=255)
    band = Image.new("L", (pw * k, h * k), 0)
    ImageDraw.Draw(band).line(pts, fill=255, width=11 * k, joint="curve")
    under, band = (m.resize((pw, h), Image.Resampling.LANCZOS) for m in (under, band))
    white, yellow = Image.new("RGB", (pw, h), (255, 255, 255)), Image.new("RGB", (pw, h), (255, 237, 0))

    items = []
    for p in paths[:4]:
        key = os.path.splitext(os.path.basename(p))[0]
        items.append((Image.open(p).convert("RGB"), FOCUS.get(key, (0.5, 0.45))))
    frames = []
    for i, item in enumerate(items):
        nxt = items[(i + 1) % len(items)]
        for f in range(per):
            cur = shot(item, (f + fade) / (per + fade))
            if len(items) > 1 and f >= per - fade:
                g = (f - (per - fade) + 1) / (fade + 1)
                cur = Image.blend(cur, shot(nxt, (f - (per - fade)) / (per + fade)), g)
            cur = Image.composite(white, cur, under)
            cur = Image.composite(yellow, cur, band)
            canvas = Image.new("RGB", (w, h), (255, 255, 255))
            canvas.paste(cur, (x0, 0), ramp)
            frames.append(canvas)
    return frames, 170


def make_hero(root, out):
    """writes the GIF and returns True when photos were used"""
    found = photos(root)
    frames, ms = photo_frames(found) if found else road_frames()
    # one shared palette stops the colours flickering between frames
    sample = Image.new("RGB", (frames[0].width, frames[0].height * 4))
    for j in range(4):
        sample.paste(frames[j * (len(frames) - 1) // 3], (0, j * frames[0].height))
    palette = sample.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    out_frames = [f.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
    out_frames[0].save(out, save_all=True, append_images=out_frames[1:], duration=ms, loop=0, optimize=False, disposal=1)
    return bool(found)
