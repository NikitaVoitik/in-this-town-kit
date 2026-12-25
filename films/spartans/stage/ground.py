"""The shape of the narrow road, the mountain and the coast. Only numpy, no Blender.

height(x, y)       arrays -> arrays           ground(x, y)      one point, fast, for people          coast(x, y)    studs from the water, + = sea
PATH               the secret path            ROUTE             the way of the cannons               LEDGE, RISE, CAMP    places

The road runs along Y, the mountain is in the west (-X), the sea in the east (+X)."""

import math

import numpy as np

SEA = -14.0  # the water line
LEDGE = (-90.0, -64.0, -25.0, 45.0, 105.0)  # x0, x1, y0, y1, z: a shelf above the wall
RISE = (-14.0, -135.0, 3.0)  # Napoleon's table
CAMP = (-8.0, 150.0, 0.0)
SNOWLINE = 150.0
DROP = 0.0  # narrows(drop=11): the plain in the south lies this much lower, the road climbs from it up to the wall
# ---------------------------------------------------------------- noise
_r = np.random.default_rng(11)
_P = np.concatenate([_r.permutation(256)] * 2).astype(np.int32)
_G = _r.normal(size=(256, 3))
_G = (_G / np.linalg.norm(_G, axis=1)[:, None]).astype(np.float32)
_J = _r.random((256, 4)).astype(np.float32)


def _hash(i, j, k):
    return _P[(_P[(_P[i & 255] + j) & 255] + k) & 255]


def gn(x, y, z=0.0, seed=0):
    """Gradient noise, about -0.7 .. 0.7."""
    x, y, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32), np.asarray(z, np.float32))
    z = z + seed * 17.31
    i, j, k = np.floor(x), np.floor(y), np.floor(z)
    u, v, w = x - i, y - j, z - k
    i, j, k = i.astype(np.int32), j.astype(np.int32), k.astype(np.int32)
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    a, b, c = f(u), f(v), f(w)
    out = 0
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                g = _G[_hash(i + di, j + dj, k + dk)]
                out = out + (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c) * (
                    g[..., 0] * (u - di) + g[..., 1] * (v - dj) + g[..., 2] * (w - dk)
                )
    return out


def fbm(x, y, z=0.0, n=4, seed=0, gain=0.5):
    out, a, s = 0, 1.0, 1.0
    for o in range(n):
        out = out + a * gn(np.asarray(x) * s, np.asarray(y) * s, np.asarray(z) * s, seed + o)
        a *= gain
        s *= 2.03
    return out


def ridged(x, y, n=4, seed=0):
    out, a, s, t = 0, 1.0, 1.0, 0
    for o in range(n):
        out = out + a * (1 - 1.7 * np.abs(gn(np.asarray(x) * s, np.asarray(y) * s, 0, seed + o)))
        t += a
        a *= 0.5
        s *= 2.07
    return out / t


def cells(x, y, z, seed=0):
    """Blocks: nearest and second nearest cell point and a random number (0..1) of the nearest one."""
    x, y, z = (np.asarray(q, np.float32) for q in (x, y, z))
    z = z + seed * 13.7
    i, j, k = (np.floor(q).astype(np.int32) for q in (x, y, z))
    f1 = np.full(x.shape, 9.0, np.float32)
    f2 = f1.copy()
    who = np.zeros(x.shape, np.int32)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for dk in (-1, 0, 1):
                h = _hash(i + di, j + dj, k + dk)
                q = _J[h]
                d = np.maximum(
                    np.maximum(np.abs(i + di + q[..., 0] - x), np.abs(j + dj + q[..., 1] - y)),
                    np.abs(k + dk + q[..., 2] - z),
                ) * 0.75 + 0.25 * np.sqrt(
                    (i + di + q[..., 0] - x) ** 2 + (j + dj + q[..., 1] - y) ** 2 + (k + dk + q[..., 2] - z) ** 2
                )
                m = d < f1
                f2 = np.where(m, f1, np.minimum(f2, d))
                who = np.where(m, h, who)
                f1 = np.where(m, d, f1)
    return f1, f2, _J[who, 3]


def joints(x, y, k, seed=0):
    """Cracks seen from above, others in every layer k: distance to the nearest crack and a random number (0..1) of the block."""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    k = np.asarray(k).astype(np.int32) + seed * 31
    i, j = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32)
    f1 = np.full(x.shape, 9.0, np.float32)
    f2 = f1.copy()
    who = np.zeros(x.shape, np.int32)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            h = _hash(i + di, j + dj, k)
            q = _J[h]
            dx, dy = np.abs(i + di + 0.15 + 0.7 * q[..., 0] - x), np.abs(j + dj + 0.15 + 0.7 * q[..., 1] - y)
            d = 0.6 * np.maximum(dx, dy) + 0.4 * np.hypot(dx, dy)
            m = d < f1
            f2 = np.where(m, f1, np.minimum(f2, d))
            who = np.where(m, h, who)
            f1 = np.where(m, d, f1)
    return f2 - f1, _J[who, 3]


def crag(x, y, z):
    """Limestone: beds of rock one on the other, split by upright cracks. How far each point stands out (studs) and how deep in a crack it is (0..1)."""
    wx, wy = 4.0 * fbm(x * 0.045, y * 0.045, z * 0.045, 2, 70), 4.0 * fbm(x * 0.045, y * 0.045, z * 0.045, 2, 71)
    zz = z + 0.11 * y - 0.05 * x + 20 * fbm(x * 0.008, y * 0.008, 0, 2, 72) + 0.35 * wx

    def beds(T, S, seed):
        u = zz / T + 0.30 * np.sin(zz * 0.12 + seed * 1.7)
        k = np.floor(u)
        v = u - k
        k = k.astype(np.int32)
        j, r = joints((x + wx) / S, (y + wy) / S, k, seed)
        return _J[_hash(k, k * 0 + seed, k * 0 + 5), 0], r, step(0.13, 0.0, j), step(0.10, 0.0, np.minimum(v, 1 - v)), v

    l1, b1, j1, h1, v1 = beds(16.0, 19.0, 1)
    l2, b2, j2, h2, v2 = beds(5.2, 7.5, 2)
    rough = step(-0.25, 0.25, fbm(x * 0.025, y * 0.025, z * 0.025, 2, 74))
    push = (
        6.0 * (l1 - 0.5)
        + 5.0 * (b1 - 0.5)
        - 2.6 * j1
        - 1.0 * h1
        - 1.6 * v1
        + (0.45 + 0.75 * rough) * (1.6 * (l2 - 0.5) + 1.8 * (b2 - 0.5) - 0.8 * j2 - 0.5 * h2)
        + 0.35 * fbm(x * 0.3, y * 0.3, z * 0.3, 2, 76)
    )
    return push, np.clip(np.maximum(np.maximum(j1, 0.7 * h1), (0.35 + 0.45 * rough) * np.maximum(j2, 0.6 * h2)), 0, 1)


def step(a, b, x):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def curve(pts, n=10):
    """A smooth line through points (any number of coordinates)."""
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.arange(n) / n:
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    out.append(P[-2])
    return np.array(out)


def line_dist(x, y, L):
    """Distance to a line, and the other coordinates of the line at the nearest place."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    best = np.full(x.shape, 1e9)
    rest = np.zeros(x.shape + (L.shape[1] - 2,))
    for a, b in zip(L, L[1:]):
        d = b[:2] - a[:2]
        u = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(1e-9, d @ d), 0, 1)
        q = np.hypot(x - a[0] - u * d[0], y - a[1] - u * d[1])
        m = q < best
        best = np.where(m, q, best)
        rest = np.where(m[..., None], a[2:] + (b[2:] - a[2:]) * u[..., None], rest)
    return best, rest


def inside(x, y, L):
    c = np.zeros(np.shape(x), bool)
    for a, b in zip(L, np.roll(L, -1, 0)):
        with np.errstate(divide="ignore", invalid="ignore"):
            c ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
    return c


# ---------------------------------------------------------------- the lines of the map
_ys = np.array(
    [
        -4000,
        -2400,
        -1500,
        -900,
        -560,
        -380,
        -270,
        -200,
        -150,
        -110,
        -84,
        -40,
        0,
        40,
        84,
        108,
        140,
        200,
        300,
        420,
        620,
        900,
        1500,
        2400,
        4000,
    ],
    float,
)
_xe = np.array(
    [
        2000,
        1300,
        800,
        430,
        290,
        200,
        140,
        104,
        70,
        42,
        30,
        27,
        26,
        27,
        29,
        38,
        58,
        84,
        78,
        120,
        96,
        190,
        420,
        700,
        1200,
    ],
    float,
)
_yy = np.linspace(-4000, 4000, 4001)
_k = np.exp(-((np.arange(-12, 13) / 5.0) ** 2))
_k /= _k.sum()
_XE = np.convolve(np.pad(np.interp(_yy, _ys, _xe), 12, mode="edge"), _k, "valid")


def coast(x, y):
    """Distance from the water's edge, + is the sea."""
    a = 2.6 + 15 * step(100, 420, np.abs(y)) + 70 * step(500, 2200, np.abs(y))
    w = np.where(np.abs(y) < 200, fbm(np.asarray(x) * 0.03, np.asarray(y) * 0.045, 0, 3, 3), 0)
    w2 = fbm(np.asarray(x) * 0.008, np.asarray(y) * 0.008, 0, 4, 5)
    return np.asarray(x) - np.interp(y, _yy, _XE) - 3.0 * w - (a - 2.6) * w2


FOOT = curve(
    [
        (-22, -86),
        (-22.5, -50),
        (-22, 0),
        (-22.5, 50),
        (-22, 86),
        (-34, 104),
        (-62, 116),
        (-96, 127),
        (-140, 133),
        (-190, 106),
        (-224, 60),
        (-243, 6),
        (-238, -52),
        (-212, -104),
        (-170, -142),
        (-130, -150),
        (-92, -144),
        (-58, -124),
        (-34, -103),
        (-22, -86),
    ],
    3,
)
TOPS = curve(
    [
        (-120, -112, 132),
        (-128, -88, 162),
        (-141, -52, 192),
        (-147, -30, 210),
        (-153, 6, 252),
        (-152, 24, 250),
        (-146, 48, 216),
        (-132, 74, 178),
        (-112, 98, 118),
    ],
    3,
)
PATH = curve(
    [
        (-100, -196, 1),
        (-120, -164, 2),
        (-160, -156, 12),
        (-214, -122, 28),
        (-250, -62, 44),
        (-257, 0, 50),
        (-243, 58, 44),
        (-206, 112, 28),
        (-154, 145, 12),
        (-104, 140, 4),
        (-74, 126, 1),
        (-52, 112, 0),
    ],
    4,
)
ROUTE = curve(
    [
        (-104, -124, 116),
        (-117, -106, 141),
        (-125, -90, 160),
        (-133, -70, 176),
        (-140, -52, 192),
        (-143, -36, 205),
        (-138, -22, 201),
        (-126, -16, 180),
        (-112, -20, 152),
        (-100, -26, 128),
        (-90, -24, 110),
        (-82, -14, 105),
    ],
    4,
)
NOSE = (
    -129.6,
    -43.6,
)  # a rock that stands out over the gully beside the climb (u 0.50): room for a camera or a man, eleven studs from the middle
GULF = curve(
    [
        (-121, -30, 146),
        (-121, -46, 128),
        (-117, -64, 108),
        (-101, -84, 78),
        (-80, -103, 38),
        (-60, -120, 6),
        (-50, -132, 1),
    ],
    3,
)  # a deep gully on the right hand of the climb, down to the plain
LOW = curve(
    [
        (260, 1900),
        (110, 900),
        (34, 560),
        (-14, 380),
        (-52, 285),
        (-84, 218),
        (-112, 178),
        (-162, 163),
        (-222, 128),
        (-260, 66),
        (-273, 0),
        (-266, -66),
        (-232, -134),
        (-196, -176),
        (-206, -236),
        (-286, -340),
        (-420, -500),
        (-640, -760),
        (-1000, -1250),
        (-1500, -2600),
    ],
    4,
)  # the open land ends here, the back country begins

_FT = np.array([0, 0.10, 0.20, 0.32, 0.45, 0.60, 0.78, 0.90, 1.0])
_FZ = np.array([0, 0.17, 0.30, 0.44, 0.555, 0.675, 0.83, 0.925, 1.0])


def along(x, y, L, k, s=30.0):
    """A value of a line (column k), softly mixed from its nearer points, so that no creases run away from its bends."""
    n = d = 0
    for p in L:
        w = 1 / ((x - p[0]) ** 2 + (y - p[1]) ** 2 + s) ** 2
        n = n + w * p[k]
        d = d + w
    return n / d


def range_(x, y):
    """Mountains behind and beside: how high the back country stands."""
    L = np.vstack([LOW, [[-9000, -2600], [-9000, 1900]]])
    d, _ = line_dist(x, y, LOW)
    d = np.where(inside(x, y, L), d, 0.0)
    south = step(-700, -1250, y)
    m = np.maximum(step(0, 210, d), 0.5 * south)
    u, v = np.asarray(x) * 0.0036, np.asarray(y) * 0.0036
    wx, wy = 0.11 * fbm(u * 2, v * 2, 0, 2, 40), 0.11 * fbm(u * 2, v * 2, 0, 2, 50)
    r = np.clip(ridged(u + wx, v + wy, 3, 30), 0, 1)
    return m * (34 + 205 * r**1.6) + step(0, 26, d) * (
        9 + 8 * fbm(np.asarray(x) * 0.03, np.asarray(y) * 0.03, 0, 3, 33)
    )


def brink(y):
    """x of the front edge of the ledge."""
    return LEDGE[1] - 2.2 + 4.5 * fbm(np.asarray(y, float) * 0.055, 3.3, 0, 3, 24)


def height(x, y, fine=True):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    c = coast(x, y)
    # low country: the road is flat, the plain and the camp roll a little
    flat = np.maximum(step(130, 92, np.abs(y)), 0)
    roll = 1.5 * fbm(x * 0.013, y * 0.013, 0, 3, 7) + 0.5 * fbm(x * 0.05, y * 0.05, 0, 2, 8)
    camp = step(74, 40, np.hypot((x - CAMP[0]) * 0.9, y - CAMP[1]))
    z = roll * (1 - flat) * (1 - 0.92 * camp) + 13 * step(-300, -620, y) * step(20, -300, x) + 10 * step(230, 380, y)
    d = np.hypot(x - RISE[0], y - RISE[1])
    z = z * step(9, 24, d) + (RISE[2] + 0.02 * y - 0.02 * RISE[1]) * step(26, 8.5, d)
    z = z + range_(x, y)
    near = (x > -330) & (x < 0) & (y > -268) & (y < 217)
    if near.any():
        X, Y, z0 = x[near], y[near], z[near]
        dp, _ = line_dist(X, Y, PATH)
        zp = along(X, Y, PATH, 2, 16.0)
        floor = zp * step(70, 8, dp)
        z0 = z0 + floor
        wx, wy = 12 * fbm(X * 0.017, Y * 0.017, 0, 2, 12), 12 * fbm(X * 0.017, Y * 0.017, 0, 2, 13)
        q = step(-23, -52, X)
        U, W = X + wx * q + 1.8 + 2.4 * fbm(Y * 0.055, 9.1, 0, 3, 26), Y + wy * q
        a, _ = line_dist(U, W, FOOT)
        a = np.where(inside(U, W, FOOT), a, 0.0)
        b, _ = line_dist(U, W, TOPS)
        top = along(U, W, TOPS, 2)
        r = a / np.maximum(a + b, 1e-6)
        f = np.interp(r, _FT, _FZ)
        h = top * f
        g = 0.75 * (ridged(U * 0.011, W * 0.011, 2, 19) - 0.5) + 0.5 * (ridged(U * 0.024, W * 0.024, 2, 20) - 0.55)
        h = h * (1 + 0.62 * g * np.clip(4 * r * (1 - r), 0, 1) * step(0.03, 0.2, r))  # ribs and gullies
        # under the ledge a straight face, so that the wall on the road is in plain view from above
        lx0, lx1, ly0, ly1, lz = LEDGE
        lx1 = brink(Y)
        my = step(ly0 - 30, ly0 - 4, Y) * step(ly1 + 32, ly1 + 4, Y)
        cut = 0.10 * np.clip(ridged(Y * 0.045 + 0.12 * wx, X * 0.008, 3, 25) - 0.35, 0, 1)
        fx = -23.6 - 2.4 * fbm(Y * 0.055, 9.1, 0, 3, 26)
        face = lz * np.clip((fx - X) / (fx - lx1), 0, 1.0) ** (0.95 + cut * 4)
        k = my * step(lx1 - 14, lx1 + 2, X)
        h = h * (1 - k) + face * k
        shelf = lz + 0.25 * fbm(X * 0.12, Y * 0.12, 0, 2, 14)
        wob = 5.0 * fbm(X * 0.05, Y * 0.05, 0, 3, 15)
        ey = np.maximum(ly0 - Y, Y - ly1) + wob
        e = np.maximum(np.maximum(X - lx1, lx0 - X - wob), ey)
        on = step(1.6, -0.6, e)
        back = np.maximum(lx0 - X - wob, ey)
        h = np.where((back < 22) & (X < lx1 + 1), np.minimum(h, shelf + 4.6 * np.maximum(0, back) ** 1.05), h)
        h = np.where((X > lx1) & (my > 0.5), np.minimum(h, shelf), h)
        h = h * (1 - on) + np.minimum(shelf, np.maximum(h, shelf * step(6, 0, ey))) * on
        # benches of limestone: steep risers, narrow ledges
        T = 13.0
        w = 11 * fbm(X * 0.022, Y * 0.022, 0, 3, 16)
        u = (h + w) / T
        i = np.floor(u)
        v = u - i
        ben = (i + step(0.38, 0.92, v) * 0.88 + 0.12 * v) * T - w
        kb = (
            0.85
            * step(4, 14, h)
            * step(lz + 95, lz + 30, h)
            * (1 - on)
            * step(0.98, 0.80, r)
            * step(-0.22, 0.25, fbm(X * 0.02, Y * 0.02, 0, 2, 17))
        )
        h = h + (ben - h) * kb * (1 - 0.75 * k)
        dg, _ = line_dist(X, Y, GULF)
        zg = along(X, Y, GULF, 2, 12.0) + 9 * fbm(X * 0.06, Y * 0.06, 0, 3, 29)
        side_ = 3.5 + 2.2 * fbm(X * 0.045, Y * 0.045, 0, 3, 27)
        h = np.where(
            dg < 60, smin(h, zg + side_ * np.maximum(0, dg - 2.5 - 9 * fbm(X * 0.05, Y * 0.05, 0, 3, 28)), 5.0), h
        )
        h = np.where(a > 0, h, 0)
        dr, _ = line_dist(X, Y, ROUTE)
        zr = along(X, Y, ROUTE, 2, 9.0)
        kr = step(14.0, 8.5, dr + 4.0 * fbm(X * 0.055, Y * 0.055, 0, 2, 18) + 2.6 * fbm(X * 0.17, Y * 0.17, 0, 2, 30))
        dn = np.hypot(X - NOSE[0], Y - NOSE[1]) + 5.0 * fbm(X * 0.12, Y * 0.12, 0, 3, 31)
        kn = step(9.5, 5.0, dn)
        zr = zr + (197.8 - zr) * kn * step(4.5, 9, dr)
        kr = np.maximum(kr, kn) * (1 - on)
        h = h * (1 - kr) + zr * kr
        kp = step(11.0, 4.2, dp)
        z[near] = np.maximum(z0, h + (z0 - floor) * step(20, 0, h)) * (1 - kp) + zp * kp
    if fine:
        z = z + (0.05 * fbm(x * 0.55, y * 0.55, 0, 2, 21)) * step(300, 160, np.abs(y))
    if DROP:
        z = z - DROP * step(-32, -84, y)
    # the edge: a low cliff at the road, a beach further south
    w = 1.6 + 46 * step(-190, -330, y) + 26 * step(1500, 3000, np.abs(y))
    lip = (
        1.3 * np.clip(fbm(x * 0.16, y * 0.16, 0, 3, 22) + 0.25, 0, 1) * step(-5.5, -1.5, c) * step(150, 100, np.abs(y))
    )
    down = step(-w * 1.6, w * 0.5, c)
    bed = SEA - 3.5 - 0.10 * np.clip(c, 0, 160)
    return (z + lip) * (1 - down) + bed * down


_tiles = {}


def lower_plain(drop):
    """Before anything is built: how much lower the plain in the south lies than the road at the wall."""
    global DROP
    DROP = drop
    _tiles.clear()


def ground(x, y):
    """Height under one point. The first question in each 32 x 32 patch costs a few milliseconds, the next ones nothing."""
    i, j = math.floor(x / 32), math.floor(y / 32)
    t = _tiles.get((i, j))
    if t is None:
        g = np.arange(41) * 0.8
        X, Y = np.meshgrid(i * 32 + g, j * 32 + g)
        t = _tiles[i, j] = height(X, Y).tolist()
    u, v = (x - i * 32) / 0.8, (y - j * 32) / 0.8
    a, b = int(u), int(v)
    if a > 39 or b > 39:  # rounding has put the point on the edge of the next patch
        return ground(x + 0.013, y + 0.013)
    u -= a
    v -= b
    p, q = t[b], t[b + 1]
    return (p[a] * (1 - u) + p[a + 1] * u) * (1 - v) + (q[a] * (1 - u) + q[a + 1] * u) * v
