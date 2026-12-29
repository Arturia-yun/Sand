"""Paint the distant valley and cloud sea for the oblique long shot. No image inputs."""
from pathlib import Path
import sys
import cv2
import numpy as np

OUT = Path(__file__).resolve().parents[4] / 'build' / 'uesugi-bi'
OUT.mkdir(exist_ok=True, parents=True)
H = 640 if 'draft' in sys.argv else 1600
W = int(H * 2.35)
rng = np.random.default_rng(1576)
x = np.linspace(0, 1, W, dtype='f')[None, :]
y = np.linspace(0, 1, H, dtype='f')[:, None]
X = np.ascontiguousarray(np.broadcast_to(x * (W - 1), (H, W)))
Y = np.ascontiguousarray(np.broadcast_to(y * (H - 1), (H, W)))


def noise(a, b):
    grid = rng.standard_normal((max(1, int(b)), max(1, int(a))), dtype='f')
    return cv2.resize(grid, (W, H), interpolation=cv2.INTER_CUBIC)


def clouds(a, b, n=6, fall=.51):
    t = np.zeros((H, W), 'f')
    for k in range(n):
        t += noise(a * 2.05**k, b * 2.05**k) * fall**k
    return t


def along(nx, ny, n=6, fall=.55):
    shape = np.zeros((1, W), 'f')
    for k in range(n):
        p = rng.standard_normal((1, int(nx * 2.05**k)), dtype='f')
        shape += cv2.resize(p, (W, 1), interpolation=cv2.INTER_CUBIC) * (ny * fall**k)
    return shape


def sat(z): return np.minimum(1., np.maximum(0., z))
def rgb(a): return np.asarray(a, dtype='f')
def lerp(a, b, f): return rgb(a) + (rgb(b) - rgb(a)) * sat(f)[..., None]
def soft(t):
    z = sat(t)
    return z * z * (3 - 2 * z)


def shift(a, dx, dy):
    return cv2.remap(a, np.asarray(X + dx * W, dtype='f'), np.asarray(Y + dy * H, dtype='f'),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


sx, sy = .186, .395
d = np.sqrt(((x - sx) * 2.35)**2 + (y - sy)**2)
glow = np.exp(-d**2 / .42)
light = np.exp(-d**1.46 / .091)
# High cold cloud breaks apart in a second, much finer bank.
sky = lerp((66, 91, 108), (220, 212, 183), soft((y + .2) / .89))
sky = lerp(sky, (255, 201, 138), .49 * glow + .4 * light)
flow = clouds(6, 5, 6, .49)
flow2 = clouds(6, 10, 6, .56)
w = clouds(7, 11, 8, .62)
w = shift(w, .028 * flow, .041 * flow2 - .16 * (x - .4)**2)
scrim = shift(clouds(9, 58, 7, .62), .031 * flow2, .018 * flow + .042 * x)
field = (.44 * w + .23 * scrim + .16 * flow2 + .16 * flow + .04 * noise(1060, 911)
         + .58 - 1.48 * y - .69 * glow)
cloud = lerp((62, 78, 94), (177, 173, 171), .52 + .48 * y - field * .57)
cloud = lerp(cloud, (253, 183, 113), .31 * glow + light * .67)
cloud += ((shift(field, .0015, -.011) - field) * 10)[..., None]
sky = lerp(sky, cloud, soft(field * 1.22 + .41) * .79)
edge = soft((field - shift(field, -.001, .015) - .072) * 2.4) * soft((.78-field)*1.8)
sky += rgb((23, 17, 11)) * (edge * glow)[..., None]
sky += (scrim * 3.3 + 2 * w)[..., None]
sky += (light * .65 + 1.06 * np.exp(-d**1.36/.017))[..., None] * rgb((92, 76, 59))
sky = lerp(sky, (255, 253, 220), soft((.0235 - d) / .007))
# Each horizon is built in image space, from the distant range to the forest edge.
profile = [
    ([.35,.374,.458,.498,.417,.419,.41,.379,.373,.313,.342,.31,.36,.335,.301,.276,.316], .011, .65),
    ([.39,.446,.453,.542,.503,.42,.438,.513,.437,.415,.426,.38,.361,.423,.37,.406,.362], .011, .81),
    ([.415,.419,.528,.519,.557,.509,.496,.51,.433,.4,.454,.425,.494,.476,.382,.351,.409], .015, 1.15),
    ([.41,.515,.535,.6,.577,.614,.58,.566,.52,.497,.512,.545,.471,.48,.461,.41,.37], .009, 1.75),
    ([.434,.493,.526,.58,.572,.632,.676,.636,.584,.549,.573,.53,.497,.557,.536,.512,.448], .009, 2.7),
    ([.575,.602,.685,.65,.654,.696,.703,.675,.632,.68,.633,.609,.589,.532,.546,.492,.516], .007, 4.8),
    ([.625,.666,.693,.712,.73,.737,.766,.754,.722,.699,.695,.675,.665,.634,.625,.605,.561], .005, 7.0),
]
# Dry-brush, lit ridges and irregular stands of conifers. A narrow inverted V is
# drawn for each near tree, with fringing from the white-noise field at the crown.
for i, (heights, strength, tree_size) in enumerate(profile):
    print('valley layer', i+1, flush=True)
    rng = np.random.default_rng(6981+i)
    base = np.interp(x, np.linspace(0, 1, len(heights)), heights).astype('f')
    base += along(34, strength, 7, .565) + along(97, strength * .4, 7, .52)
    if i > 1:
        rough = base.copy()[0]
        cover = sat(.79 + along(25, .3) + along(200, .21))[0]
        for j in range(int(3760 * 2 / tree_size)):
            k = rng.integers(W)
            h = (.0016 + rng.random()**1.71 * .0048) * tree_size * H * cover[k]
            dx = max(1, int(h * rng.uniform(.07, .25)))
            l = max(0, k-dx); r = min(k+dx+1, W)
            crown = (1 - np.abs(k-np.arange(l, r))/(dx+.1))**.57
            a = (.87+rng.random(r-l) * .25) * h * crown
            rough[l:r] = np.minimum(rough[l:r], base[0,k] - a / H)
        treeline = rough[None,:]
    else:
        treeline = base
    rng = np.random.default_rng(3177+i)
    distance = y - base
    along_slope = clouds(45, 7, 6, .615)
    pine = noise(1260, 400)*.21 + noise(655, 175)*.27 + noise(200, 55)*.32
    shade = shift(along_slope, .51 * distance + flow2*.018 + w*.009, distance*.15)
    rock = shade - .68 * shift(shade, .005, .011)
    # Blue-grey ridges with a soft amber sky reflection near the light source.
    depth = (i / 6.)**.96
    fog = lerp((150, 161, 164), (255, 217, 169), glow * .66 + light * .54)
    ridge = lerp((117, 134, 148), (35, 50, 57), np.array(depth, dtype='f'))
    illum = sat(1 - .76 * depth) * .25 * glow + .75 * light
    texture = (rock * 6 + pine * (4 + 9*depth) + 2.1 * shade + 3.5*flow)
    texture *= .91 - .64 * soft((distance-.045)*14)
    ridge = lerp(ridge + texture[...,None], (236, 179, 133), illum)
    if i == 0:
        frost = soft((.357 - y + .035*shade + .016*pine)*25) * sat((.053 - distance) * 22)
        ridge = lerp(ridge, (230,225,216), frost*.47)
    mist = shift(clouds(10, 49, 5, .52), .028 * flow, .022 * flow2)
    density = soft((distance + .011*mist + .012*flow + .015) / (.155+.022*depth))
    cloud_belt = np.exp(-((y-(.5+.044*i)+mist*.009+.009*scrim)/.041)**2)
    mix = .28*(1-depth) + .6*density + .09*mist + .15 * glow + cloud_belt * .23
    layer = lerp(ridge, fog, np.minimum(.98, mix))
    sky = lerp(sky, layer, soft((y - treeline)*H + .5))
# Low valley mist prevents a dark horizon line under the camera.
sky = lerp(sky, lerp((136,146,142), (241,205,159), glow*.81), soft((y-.66)/.151))
sky += np.exp(-d**1.45/.085)[...,None]*rgb((39,25,11))
sky += rng.standard_normal((H,W,1),dtype='f')*1.15
cv2.imwrite(str(OUT/'valley.png'), np.clip(sky[...,::-1],0,255).astype('u1'))
