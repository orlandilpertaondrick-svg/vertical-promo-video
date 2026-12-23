"""换底图（深度 B）用的三个小工具，只依赖 Pillow。在项目目录里运行：

  python3 -I tools/plates.py check img/town_day.jpg img/town_dawn.jpg
      量两张底图有没有错位（只比镇子区域的轮廓，换了光线也能比）。
      输出 dx / dy / scale：都是 0、1.000 才能直接叠化；偏了就重新生成那张，或加 --fix 新文件名 按测出的量拉回来。

  python3 -I tools/plates.py lock img/town_night.jpg 新生成的加了灯塔的图.png img/town_night_tower.jpg
      「只加一样东西」的图（灯塔、新增一排店）用它收尾：自动找出改动的区域，区域外全部换回原图，
      这样两张图叠化、擦出时别处看不出变化（存 .png 才是逐像素一致，.jpg 有细微的压缩误差）。

  python3 -I tools/plates.py grid img/town_day.jpg 0,700,560,1260
      在底图的一块区域上画 25/50 像素的坐标格，放大 2 倍存到 out/grid.jpg，用来量 GEO 里的坐标。

所有图都先缩放到 1080×1920 再处理（AI 出图常见 1530×2720，同为 9:16）。
"""
import os
import sys
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat
except ImportError:
    raise SystemExit('缺少 Pillow：先 pip install pillow；用 --user 装的，运行时去掉 -I')

W, H = 1080, 1920
TOWN = (60, 700, 1020, 1800)   # 比对区域：镇子所在的下半部分（天空不参与）


def load(p):
    return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)


def edges(im, k):
    g = ImageOps.autocontrast(im.convert('L').resize((W // k, H // k), Image.BILINEAR), cutoff=1)
    return g.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1))


def warp(im, s, dx, dy, size):
    cx, cy = size[0] / 2, size[1] / 2
    return im.transform(size, Image.AFFINE, (1 / s, 0, cx - (cx + dx) / s, 0, 1 / s, cy - (cy + dy) / s), Image.BICUBIC)


def score(eb, eo, roi):
    return ImageStat.Stat(ImageChops.difference(eb.crop(roi), eo.crop(roi))).mean[0]


def search(b, o, k, scales, rng, start=(0, 0)):
    eb, eo = edges(b, k), edges(o, k)
    roi = tuple(v // k for v in TOWN)
    best = None
    for s in scales:
        for dx in rng:
            for dy in rng:
                X, Y = start[0] / k + dx, start[1] / k + dy
                sc = score(eb, warp(eo, s, X, Y, eb.size), roi)
                if best is None or sc < best[0]:
                    best = (sc, s, X * k, Y * k)
    return best


def check(base, other, fix=None):
    b, o = load(base), load(other)
    c = search(b, o, 4, [0.97, 0.98, 0.99, 1.0, 1.01, 1.02, 1.03], range(-8, 9))
    f = search(b, o, 2, [c[1] - 0.005, c[1], c[1] + 0.005], range(-3, 4), start=(c[2], c[3]))
    f = search(b, o, 1, [f[1]], range(-2, 3), start=(f[2], f[3]))      # 前两步最细只到 2 像素，最后按原尺寸逐像素定
    ok = abs(f[1] - 1) < 0.003 and abs(f[2]) < 1 and abs(f[3]) < 1
    print('%s → %s  dx=%+.0f dy=%+.0f scale=%.3f  %s' % (os.path.basename(other), os.path.basename(base), f[2], f[3], f[1],
          '对齐（可以叠化）' if ok else '错位：重新生成，或加 --fix 新文件名 拉回来'))
    if fix:
        warp(o, f[1], f[2], f[3], (W, H)).save(fix, quality=88)
        print('已拉回 →', fix)


def lock(base, edited, out, thr=18, grow=25, feather=10):
    b, e = load(base), load(edited)
    d = ImageChops.difference(b, e).convert('L').filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > thr else 0)
    box = d.getbbox()
    if not box:
        print('两张图没有明显差别，没有可保留的改动'); return
    m = d.filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(feather))
    Image.composite(e, b, m).save(out, quality=95, subsampling=0, optimize=True)      # 高质量存：别处只剩 JPEG 压缩的细微误差，看不出来
    print('改动区域 x %d–%d、y %d–%d，其余换回原图 → %s（看一眼区域对不对：太大说明 AI 改了别处）' % (box[0], box[2], box[1], box[3], out))


def grid(src, box):
    x0, y0, x1, y1 = [int(v) for v in box.split(',')]
    im = load(src)
    d = ImageDraw.Draw(im)
    for x in range((x0 // 25) * 25, x1, 25):
        d.line([(x, y0), (x, y1)], fill=(255, 0, 0) if x % 50 == 0 else (255, 160, 160))
        if x % 50 == 0:
            d.text((x + 2, y0 + 2), str(x), fill=(255, 0, 0))
    for y in range((y0 // 25) * 25, y1, 25):
        d.line([(x0, y), (x1, y)], fill=(0, 0, 255) if y % 50 == 0 else (160, 160, 255))
        if y % 50 == 0:
            d.text((x0 + 2, y + 2), str(y), fill=(0, 0, 255))
    c = im.crop((x0, y0, x1, y1))
    os.makedirs('out', exist_ok=True)
    c.resize((c.width * 2, c.height * 2)).save('out/grid.jpg', quality=90)
    print('坐标格 → out/grid.jpg（图上标的数字就是底图坐标，放大了 2 倍）')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'check':
        check(a[1], a[2], a[a.index('--fix') + 1] if '--fix' in a else None)
    elif len(a) == 4 and a[0] == 'lock':
        lock(a[1], a[2], a[3])
    elif len(a) == 3 and a[0] == 'grid':
        grid(a[1], a[2])
    else:
        print(__doc__)
