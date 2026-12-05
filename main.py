# u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8: one cute puppy drawn with code (pure stdlib Python).
import struct
import zlib
import math
import os

W = 900
H = 900
fb = bytearray(W * H * 3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 3
        fb[idx] = c[0]
        fb[idx+1] = c[1]
        fb[idx+2] = c[2]

def hspan(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    if x0 > x1:
        x0, x1 = x1, x0
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x0 > x1:
        return
    r, g, b = c
    idx = (y * W + x0) * 3
    end_idx = (y * W + x1 + 1) * 3
    while idx < end_idx:
        fb[idx] = r
        fb[idx+1] = g
        fb[idx+2] = b
        idx += 3

def ellipse(cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    ymin = max(0, int(cy - ry))
    ymax = min(H - 1, int(cy + ry))
    rx2 = rx * rx
    ry2 = ry * ry
    for y in range(ymin, ymax + 1):
        dy = y - cy
        if abs(dy) <= ry:
            dx = rx * math.sqrt(1.0 - (dy * dy) / ry2)
            x0 = int(math.ceil(cx - dx))
            x1 = int(math.floor(cx + dx))
            hspan(y, x0, x1, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def poly(points, c):
    if not points:
        return
    ymin = max(0, min(p[1] for p in points))
    ymax = min(H - 1, max(p[1] for p in points))
    n = len(points)
    for y in range(ymin, ymax + 1):
        nodes = []
        j = n - 1
        for i in range(n):
            xi, yi = points[i]
            xj, yj = points[j]
            if (yi < y and yj >= y) or (yj < y and yi >= y):
                if yi != yj:
                    nodes.append(xi + (y - yi) * (xj - xi) / (yj - yi))
            j = i
        nodes.sort()
        i = 0
        while i < len(nodes) - 1:
            x0 = int(math.ceil(nodes[i]))
            x1 = int(math.floor(nodes[i+1]))
            hspan(y, x0, x1, c)
            i += 2

def rrect(x, y, w, h, r, c):
    r = max(0, min(r, w // 2, h // 2))
    if r == 0:
        hspan_rect = lambda yy: hspan(yy, x, x + w - 1, c)
        for yy in range(max(0, y), min(H, y + h)):
            hspan_rect(yy)
        return
    circle(x + r, y + r, r, c)
    circle(x + w - 1 - r, y + r, r, c)
    circle(x + r, y + h - 1 - r, r, c)
    circle(x + w - 1 - r, y + h - 1 - r, r, c)
    for yy in range(max(0, y + r), min(H, y + h - r)):
        hspan(yy, x, x + w - 1, c)
    for yy in range(max(0, y), min(H, y + r)):
        hspan(yy, x + r, x + w - 1 - r, c)
    for yy in range(max(0, y + h - r), min(H, y + h)):
        hspan(yy, x + r, x + w - 1 - r, c)

def ring(cx, cy, r, t, c):
    if r <= 0 or t <= 0:
        return
    r_out = r
    r_in = max(0, r - t)
    ymin = max(0, int(cy - r_out))
    ymax = min(H - 1, int(cy + r_out))
    r_out2 = r_out * r_out
    r_in2 = r_in * r_in
    for y in range(ymin, ymax + 1):
        dy = y - cy
        dy2 = dy * dy
        if dy2 <= r_out2:
            dx_out = math.sqrt(r_out2 - dy2)
            if dy2 < r_in2:
                dx_in = math.sqrt(r_in2 - dy2)
                x0_1 = int(math.ceil(cx - dx_out))
                x1_1 = int(math.floor(cx - dx_in))
                hspan(y, x0_1, x1_1, c)
                x0_2 = int(math.ceil(cx + dx_in))
                x1_2 = int(math.floor(cx + dx_out))
                hspan(y, x0_2, x1_2, c)
            else:
                x0 = int(math.ceil(cx - dx_out))
                x1 = int(math.floor(cx + dx_out))
                hspan(y, x0, x1, c)

def vgrad(top, bottom):
    for y in range(H):
        f = y / (H - 1)
        r = int(top[0] * (1 - f) + bottom[0] * f)
        g = int(top[1] * (1 - f) + bottom[1] * f)
        b = int(top[2] * (1 - f) + bottom[2] * f)
        hspan(y, 0, W - 1, (r, g, b))

def save_png(path):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', 0xFFFFFFFF & zlib.crc32(tag + data))
    
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        start = y * stride
        raw.extend(fb[start:start + stride])
        
    compressed = zlib.compress(bytes(raw), 6)
    
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', compressed) + chunk(b'IEND', b'')
    
    with open(path, 'wb') as f:
        f.write(png)

def draw_heart(x, y, size, c):
    circle(x - size//2, y - size//2, size//2, c)
    circle(x + size//2, y - size//2, size//2, c)
    poly([(x - size, y - size//4), (x + size, y - size//4), (x, y + size)], c)

def draw_paw(x, y, scale, c):
    circle(x, y, int(6 * scale), c)
    circle(x - int(8 * scale), y - int(6 * scale), int(3.5 * scale), c)
    circle(x + int(8 * scale), y - int(6 * scale), int(3.5 * scale), c)
    circle(x - int(12 * scale), y, int(3 * scale), c)
    circle(x + int(12 * scale), y, int(3 * scale), c)

def draw_flower(cx, cy, petal_c, center_c):
    for angle_deg in range(0, 360, 72):
        rad = math.radians(angle_deg)
        px_c = int(cx + 18 * math.cos(rad))
        py_c = int(cy + 18 * math.sin(rad))
        circle(px_c, py_c, 10, petal_c)
    circle(cx, cy, 8, center_c)

def draw_background():
    vgrad((255, 235, 225), (255, 248, 240))
    
    cx, cy = 450, 480
    for r in range(350, 50, -10):
        f = (350 - r) / 300.0
        cr = int(255 * (1 - f) + 255 * f)
        cg = int(235 * (1 - f) + 242 * f)
        cb = int(225 * (1 - f) + 235 * f)
        # Soft subtle additive blend simulation via direct draw
        pass
    for y in range(cy - 250, cy + 250):
        for x in range(cx - 250, cx + 250):
            dist = math.hypot(x - cx, y - cy)
            if dist < 250:
                factor = (1.0 - dist / 250.0) * 0.12
                idx = (y * W + x) * 3
                if 0 <= x < W and 0 <= y < H:
                    fb[idx]   = min(255, int(fb[idx] * (1 - factor) + 255 * factor))
                    fb[idx+1] = min(255, int(fb[idx+1] * (1 - factor) + 230 * factor))
                    fb[idx+2] = min(255, int(fb[idx+2] * (1 - factor) + 245 * factor))

    # Scattered decorative elements
    heart_color = (255, 180, 200)
    draw_heart(120, 150, 24, heart_color)
    draw_heart(780, 180, 30, heart_color)
    draw_heart(820, 720, 20, heart_color)
    draw_heart(100, 750, 26, heart_color)

    paw_color = (245, 215, 205)
    draw_paw(150, 300, 1.2, paw_color)
    draw_paw(750, 350, 1.0, paw_color)
    draw_paw(200, 650, 0.9, paw_color)

    draw_flower(70, 830, (255, 150, 180), (255, 220, 100))
    draw_flower(120, 860, (255, 190, 150), (255, 230, 120))
    draw_flower(830, 840, (255, 160, 200), (255, 220, 100))
    draw_flower(780, 870, (230, 170, 255), (255, 240, 140))

def draw_puppy():
    # Tail (peeking on the left)
    rrect(280, 680, 50, 80, 25, (196, 122, 60))

    # Body (wide cream oval centred around (450, 700))
    ellipse(450, 700, 310, 250, (250, 235, 215))

    # Hind paws peeking at the sides
    ellipse(240, 780, 80, 50, (250, 235, 215))
    ellipse(660, 780, 80, 50, (250, 235, 215))

    # Ears (caramel, drooping down both sides of the head)
    ellipse(230, 420, 90, 160, (196, 122, 60))
    ellipse(670, 420, 90, 160, (196, 122, 60))

    # Head (big round cream head, centre (450, 380), radius 210)
    circle(450, 380, 210, (250, 235, 215))

    # Caramel patch over left eye area
    ellipse(360, 330, 90, 80, (196, 122, 60))

    # Blush cheeks (soft pink)
    circle(340, 440, 35, (245, 170, 185))
    circle(560, 440, 35, (245, 170, 185))

    # Eyes (HUGE glossy dark-brown, centre roughly y=350, x=370 and 530)
    # Left eye
    circle(370, 350, 42, (45, 25, 15))
    circle(355, 335, 15, (255, 255, 255))  # big highlight
    circle(385, 365, 6, (255, 255, 255))   # small highlight
    # Right eye
    circle(530, 350, 42, (45, 25, 15))
    circle(515, 335, 15, (255, 255, 255))  # big highlight
    circle(545, 365, 6, (255, 255, 255))   # small highlight

    # Eyelashes / eyebrows
    rrect(330, 300, 30, 8, 4, (45, 25, 15))
    rrect(540, 300, 30, 8, 4, (45, 25, 15))

    # Nose (dark-brown rounded triangle around (450, 410))
    poly([(450, 390), (425, 425), (475, 425)], (45, 25, 15))
    circle(438, 403, 6, (90, 60, 45))

    # Smiling mouth (split lines meeting at centre)
    # Using small ellipses/lines approximated with hspan or rrects
    rrect(430, 475, 36, 14, 6, (45, 25, 15))
    # Cover the top half to make it a smile
    rrect(430, 470, 36, 10, 5, (250, 235, 215))

    # Pink tongue sticking out below the mouth
    ellipse(450, 492, 18, 22, (255, 130, 150))
    # tongue centre line
    rrect(449, 482, 2, 14, 1, (230, 100, 120))

    # Bandana around the neck (red with white polka dots)
    # Triangle draping down
    poly([(320, 565), (580, 565), (450, 665)], (220, 40, 40))
    # Knotted band across neck
    rrect(310, 530, 280, 40, 15, (200, 30, 30))
    # Polka dots (white circles)
    circle(380, 575, 8, (255, 255, 255))
    circle(430, 605, 8, (255, 255, 255))
    circle(480, 575, 8, (255, 255, 255))
    circle(410, 565, 7, (255, 255, 255))
    circle(460, 635, 7, (255, 255, 255))

    # Front paws (at the bottom, with toe lines)
    # Left front paw
    ellipse(350, 780, 94, 84, (225, 210, 190))
    ellipse(350, 780, 90, 80, (250, 235, 215))
    rrect(320, 780, 10, 35, 5, (210, 195, 175))
    rrect(350, 785, 10, 35, 5, (210, 195, 175))
    rrect(380, 780, 10, 35, 5, (210, 195, 175))

    # Right front paw
    ellipse(550, 780, 94, 84, (225, 210, 190))
    ellipse(550, 780, 90, 80, (250, 235, 215))
    rrect(520, 780, 10, 35, 5, (210, 195, 175))
    rrect(550, 785, 10, 35, 5, (210, 195, 175))
    rrect(580, 780, 10, 35, 5, (210, 195, 175))


def main():
    draw_background()
    draw_puppy()
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    save_png(os.path.join(out_dir, 'entry.png'))

if __name__ == '__main__':
    main()