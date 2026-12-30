"""Yangi yil 2027 - fotorealistik versiya.

Shu fayl yonida 'assets' papkasi bo'lsin:
  shahar.jpg   - tungi shahar surati
  archa.png    - bezatilgan archa (foni shaffof)
  sovga.png    - sovg'a qutisi (foni shaffof)
  romashka.png, chipta.png, iphone.png, uzuk.png (foni shaffof)
Boshqarish: sovg'ani bosing, bo'sh joy = salyut, SPACE = pauza, R = qaytadan.
"""
import math
import os
import random
import sys
import pygame

W, H, WATER = 1080, 1080, 840
CX = 540
TREE_TOP, TREE_BOTTOM = 215, 850
NAME = "MUHARRAMOY"
GREETINGS = [
    "Happy New Year 2027!",
    "May your year be full of magic and joy",
    "Wishing you health, happiness and success",
    "May all your dreams come true",
    "Keep shining, my friend!",
]
BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
FILES = ["shahar.jpg", "archa.png", "sovga.png",
         "romashka.png", "chipta.png", "iphone.png", "uzuk.png"]
GIFTS = [  # fayl, yozuv, (maks. kenglik, maks. balandlik)
    ("romashka.png", "Romashka guli buketi", (420, 480)),
    ("chipta.png", "Turkiyaga avia chipta", (640, 360)),
    ("iphone.png", "Yangi iPhone", (340, 480)),
    ("uzuk.png", "Oltin olmos uzuk", (380, 380)),
]


def clamp(x):
    return max(0.0, min(1.0, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def heart(cx, cy, r, a):
    x = 16 * math.sin(a) ** 3
    y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
    return cx + x * r / 16, cy - y * r / 16


def load(name):
    img = pygame.image.load(os.path.join(ASSETS, name))
    return img.convert() if name.endswith(".jpg") else img.convert_alpha()


def fit(img, max_w, max_h):
    k = min(max_w / img.get_width(), max_h / img.get_height())
    return pygame.transform.smoothscale(
        img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))


def cover(img, w, h):
    """Suratni cho'zmasdan to'liq maydonga joylaydi (pastki qismi saqlanadi)."""
    k = max(w / img.get_width(), h / img.get_height())
    big = pygame.transform.smoothscale(
        img, (math.ceil(img.get_width() * k), math.ceil(img.get_height() * k)))
    out = pygame.Surface((w, h))
    out.blit(big, ((w - big.get_width()) // 2, h - big.get_height()))
    return out


def glow(radius, color):
    """Qora fondagi yumshoq nur (BLEND_RGB_ADD uchun)."""
    s = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -1):
        k = (1 - r / radius) ** 2.2
        pygame.draw.circle(s, [int(c * k) for c in color], (radius, radius), r)
    return s


def shadow(surf, x, y, width):
    s = pygame.Surface((width, width // 4), pygame.SRCALPHA)
    for i in range(10):
        r = s.get_rect().inflate(-i * width // 14, -i * width // 56)
        pygame.draw.ellipse(s, (0, 0, 0, 22), r)
    surf.blit(s, s.get_rect(center=(x, y)))


def text(font, msg, color):
    main_img = font.render(msg, True, color)
    out = pygame.Surface((main_img.get_width() + 8, main_img.get_height() + 8), pygame.SRCALPHA)
    dark = font.render(msg, True, (0, 0, 0))
    dark.set_alpha(120)
    for off in ((2, 4), (6, 4), (4, 6), (6, 7)):
        out.blit(dark, off)
    out.blit(main_img, (4, 2))
    return out


def gold_name(font):
    base = font.render(NAME, True, (255, 255, 255)).convert_alpha()
    grad = pygame.Surface(base.get_size(), pygame.SRCALPHA)
    h = base.get_height()
    stops = [(255, 248, 215), (240, 200, 110), (170, 118, 45), (255, 226, 150)]
    for y in range(h):
        p = y / h * 3
        i = min(2, int(p))
        col = [int(a + (b - a) * (p - i)) for a, b in zip(stops[i], stops[i + 1])]
        pygame.draw.line(grad, col, (0, y), (base.get_width(), y))
    base.blit(grad, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    return base


class Spark:
    def __init__(self, x, y, vx, vy, color, life):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.life, self.max = color, life, life

    def update(self, dt, fx):
        ox, oy = self.x, self.y
        drag = 0.16 ** dt
        self.vx *= drag
        self.vy = self.vy * drag + 70 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        k = clamp(self.life / self.max)
        if self.life < 0.5 and random.random() < 0.3:
            k = 1.0  # miltillash
        pygame.draw.line(fx, [int(c * k) for c in self.color], (ox, oy), (self.x, self.y), 3)


def firework(sparks, x, y):
    color = random.choice([(255, 210, 120), (255, 90, 80), (170, 210, 255),
                           (255, 150, 200), (150, 255, 190)])
    for _ in range(150):
        a = random.uniform(0, math.tau)
        v = 330 * random.random() ** 0.35
        sparks.append(Spark(x, y, math.cos(a) * v, math.sin(a) * v,
                            color, random.uniform(1.1, 2.1)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((740, 740))
    pygame.display.set_caption("Happy New Year 2027")
    preview = "--preview" in sys.argv
    missing = [f for f in FILES if not os.path.exists(os.path.join(ASSETS, f))]
    if missing:
        sys.exit(f"'{ASSETS}' papkasida bu suratlar yo'q: {', '.join(missing)}")
    try:
        music = os.path.join(BASE, "music.mp3")
        if os.path.exists(music):
            pygame.mixer.music.load(music)
            pygame.mixer.music.play(-1)
    except pygame.error:
        pass

    city = cover(load("shahar.jpg"), W, WATER)
    city.fill((185, 185, 200), special_flags=pygame.BLEND_RGB_MULT)  # archa ajralib tursin
    tree = fit(load("archa.png"), 620, TREE_BOTTOM - TREE_TOP)
    tree_rect = tree.get_rect(midbottom=(CX, TREE_BOTTOM))
    box = fit(load("sovga.png"), 115, 115)
    gifts = [(fit(load(f), *size), label) for f, label, size in GIFTS]
    gift_rects = [box.get_rect(midbottom=(x, TREE_BOTTOM + 25)) for x in (215, 340, 740, 865)]

    fonts = "georgia,palatinolinotype,timesnewroman"
    name_img = gold_name(pygame.font.SysFont(fonts, 108, bold=True))
    greet_font = pygame.font.SysFont(fonts, 44, italic=True)
    greets = [text(greet_font, g, (255, 240, 205)) for g in GREETINGS]
    labels = [text(greet_font, g[1], (255, 240, 205)) for g in gifts]

    warm = glow(17, (255, 180, 80))
    star = glow(150, (255, 185, 80))
    halo = glow(330, (110, 90, 55))

    # archa ustidagi miltillovchi chiroqlar (faqat archa piksellarida)
    mask = pygame.mask.from_surface(tree)
    lights = []
    while len(lights) < 70:
        x, y = random.randrange(tree.get_width()), random.randrange(tree.get_height())
        if mask.get_at((x, y)):
            lights.append((tree_rect.x + x, tree_rect.y + y, random.uniform(0, math.tau)))

    # yaqin va uzoq qor zarralari
    snow = []
    for _ in range(260):
        size = random.choices([1, 2, 4], [70, 25, 5])[0]
        flake = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
        for r in range(size * 2, 0, -1):
            pygame.draw.circle(flake, (240, 244, 255, int(210 * (1 - r / (size * 2 + 1)))),
                               (size * 2, size * 2), r)
        snow.append([random.uniform(0, W), random.uniform(0, H), size, flake,
                     random.uniform(0, math.tau)])

    canvas = pygame.Surface((W, H))
    fx = pygame.Surface((W, H))  # salyut va uchqunlar qatlami
    clock = pygame.time.Clock()
    sparks = []
    t, next_fw, active, paused = (10.0, 4.0, None, False) if preview else (0.0, 4.0, None, False)

    while True:
        dt = min(0.05, clock.tick(60) / 1000)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                paused = not paused
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                t, next_fw, active = 0.0, 4.0, None
                sparks.clear()
                fx.fill((0, 0, 0))
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                pos = (e.pos[0] * W / 740, e.pos[1] * H / 740)
                hit = [i for i, r in enumerate(gift_rects) if r.collidepoint(pos)]
                if hit and t > 5:
                    active = (hit[0], t)
                else:
                    firework(sparks, pos[0], min(pos[1], WATER - 80))
        if paused:
            continue
        t += dt

        canvas.blit(city, (0, 0))
        fx.fill((205, 200, 195), special_flags=pygame.BLEND_RGB_MULT)  # iz so'nishi
        fx.fill((3, 3, 3), special_flags=pygame.BLEND_RGB_SUB)

        if t < 2.2:  # raketa
            y = WATER - 400 * smooth(t / 2.2)
            pygame.draw.circle(fx, (255, 220, 150), (CX + random.randint(-2, 2), y), 5)
        elif t < 4.6:  # yurak
            r = 260 * (1 - (1 - clamp((t - 2.2) / 1.0)) ** 3)
            for _ in range(70):
                pygame.draw.circle(fx, (255, 120, 100),
                                   heart(CX, 440, r, random.uniform(0, math.tau)), 2)

        if t > next_fw:
            firework(sparks, random.choice([180, 270, 830, 920]), random.randint(160, 420))
            next_fw = t + random.uniform(0.9, 1.7)
        for s in sparks:
            s.update(dt, fx)
        sparks[:] = [s for s in sparks if s.life > 0]

        # salyut osmonda, archa orqasida
        bloom = pygame.transform.smoothscale(fx, (W // 8, H // 8))
        canvas.blit(pygame.transform.smoothscale(bloom, (W, H)), (0, 0),
                    special_flags=pygame.BLEND_RGB_ADD)
        canvas.blit(fx, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # suvdagi aks
        water = pygame.transform.flip(canvas.subsurface((0, WATER - (H - WATER), W, H - WATER)),
                                      False, True)
        water = pygame.transform.smoothscale(
            pygame.transform.smoothscale(water, (W // 3, H - WATER)), (W, H - WATER))
        water.fill((110, 115, 135), special_flags=pygame.BLEND_RGB_MULT)
        for row in range(0, H - WATER, 3):
            dx = int(math.sin(row * 0.13 + t * 1.8) * (2 + row * 0.04))
            canvas.blit(water, (dx, WATER + row), (0, row, W, 3))

        a = smooth((t - 3.8) / 2.2)
        if a > 0:
            halo.set_alpha(int(255 * a))
            canvas.blit(halo, (CX - 330, 250), special_flags=pygame.BLEND_RGB_ADD)
            shadow(canvas, CX, TREE_BOTTOM - 5, int(tree_rect.width * 1.1))
            tree.set_alpha(int(255 * a))
            canvas.blit(tree, tree_rect)
        if t > 6:
            for x, y, ph in lights:
                if math.sin(t * 2.2 + ph) > 0:
                    canvas.blit(warm, (x - 17, y - 17), special_flags=pygame.BLEND_RGB_ADD)
                    pygame.draw.circle(canvas, (255, 240, 200), (x, y), 2)
            canvas.blit(star, (CX - 150, tree_rect.y - 130), special_flags=pygame.BLEND_RGB_ADD)
        for i, r in enumerate(gift_rects):
            p = clamp((t - 5 - i * 0.3) / 0.9)
            if p > 0:
                lift = int((1 - smooth(p)) * 500)
                shadow(canvas, r.centerx, r.bottom - 4, int(r.width * 1.3))
                canvas.blit(box, (r.x, r.y - lift))

        for f in snow:
            x, y, size, flake, ph = f
            f[1] = (y + (22 + size * 18) * dt) % H
            f[0] = (x + math.sin(t + ph) * 12 * dt) % W
            canvas.blit(flake, (f[0], f[1]))

        k = smooth((t - 7) / 2)
        if k > 0:
            name_img.set_alpha(int(255 * k))
            canvas.blit(name_img, name_img.get_rect(center=(CX, 115)))
        if t > 9:
            gt = t - 9
            g = greets[int(gt // 5) % len(greets)]
            g.set_alpha(int(255 * min(smooth(gt % 5), smooth(5 - gt % 5))))
            canvas.blit(g, g.get_rect(center=(CX, 990)))

        if active:
            i, start = active
            age = t - start
            if age > 5:
                active = None
            else:
                al = min(smooth(age / 0.6), smooth((5 - age) / 0.8))
                dim = pygame.Surface((W, H), pygame.SRCALPHA)
                dim.fill((0, 0, 0, int(165 * al)))
                canvas.blit(dim, (0, 0))
                img = gifts[i][0]
                sc = 0.85 + 0.15 * smooth(age / 0.8)
                img = pygame.transform.rotozoom(img, math.sin(age * 1.4) * 1.5, sc)
                img.set_alpha(int(255 * al))
                canvas.blit(img, img.get_rect(center=(CX, 500)))
                labels[i].set_alpha(int(255 * al))
                canvas.blit(labels[i], labels[i].get_rect(center=(CX, 800)))

        screen.blit(pygame.transform.smoothscale(canvas, screen.get_size()), (0, 0))
        pygame.display.flip()
        if preview:
            pygame.image.save(canvas, os.path.join(BASE, "preview.png"))
            pygame.quit()
            return


if __name__ == "__main__":
    main()