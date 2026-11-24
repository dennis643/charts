#!/usr/bin/env python3
"""Generate a turkey-shaped GPX ride. Usage: turkey_gpx.py LAT LON [WIDTH_KM] [OUT.gpx]"""
import math, sys, datetime as dt

def ell(t, c=(0, 1.6), rx=1.1, ry=0.9):
    t = math.radians(t); return (c[0] + rx*math.cos(t), c[1] + ry*math.sin(t))
def arc(c, r, a0, a1, n=14):
    return [(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)), c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def line(a, b, n=6): return [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]

pts = []
def add(seq): pts.extend(seq)

# body, counter-clockwise from bottom-right leg
def leg(t):
    top = ell(t); foot = (top[0]+0.1, top[1]-1.5)
    add(line(top, foot)); add(line(foot, (foot[0]+0.35, foot[1]))); add(line((foot[0]+0.35, foot[1]), foot)); add(line(foot, top))
add([ell(-110)]); leg(-110)
add([ell(t) for t in range(-110, -70, 5)]); leg(-70)
add([ell(t) for t in range(-70, 25, 5)])
# neck + head
neck_a, neck_b = ell(25), ell(62)
hc, hr = (1.35, 3.35), 0.4
add(line(neck_a, (hc[0]+hr*math.cos(math.radians(-60)), hc[1]+hr*math.sin(math.radians(-60)))))
add(arc(hc, hr, -60, 300, 24))
add(line(arc(hc, hr, 300, 300, 1)[0], (neck_b[0], neck_b[1])))
# beak (out and back from head front)
add(line(neck_b, (hc[0]+hr, hc[1])) ); add(line((hc[0]+hr, hc[1]), (hc[0]+hr+0.45, hc[1]-0.1))); add(line((hc[0]+hr+0.45, hc[1]-0.1), (hc[0]+hr, hc[1]-0.2))); add(line((hc[0]+hr, hc[1]-0.2), neck_b))
add([ell(t) for t in range(62, 112, 5)])
# tail fan: 5 scalloped feathers from the left/top of the body
c, R = (-0.5, 1.7), 2.6
angs = [112 + i*(246-112)/5 for i in range(6)]
for i in range(5):
    a0, a1 = angs[i], angs[i+1]
    s0 = ell(a0); s1 = ell(a1)
    t0 = (c[0]+R*math.cos(math.radians(a0)), c[1]+R*math.sin(math.radians(a0)))
    t1 = (c[0]+R*math.cos(math.radians(a1)), c[1]+R*math.sin(math.radians(a1)))
    add(line(s0, t0)); add(arc((( t0[0]+t1[0])/2, (t0[1]+t1[1])/2), math.dist(t0, t1)/2, math.degrees(math.atan2(t0[1]-t1[1], t0[0]-t1[0])), math.degrees(math.atan2(t0[1]-t1[1], t0[0]-t1[0]))-180, 8)); add(line(t1, s1))
    add([ell(a0 + (a1-a0)*k/4) for k in range(5)])
add([ell(t) for t in range(246, 251, 4)])
add([ell(-110)])
# left leg
leg(-110) if False else None

def main():
    lat0 = float(sys.argv[1]) if len(sys.argv) > 1 else 39.7392
    lon0 = float(sys.argv[2]) if len(sys.argv) > 2 else -104.9903
    width_km = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
    out = sys.argv[4] if len(sys.argv) > 4 else "turkey.gpx"
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    k = width_km / (max(xs)-min(xs))   # km per unit
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    start = dt.datetime(2026, 11, 28, 15, 0, tzinfo=dt.timezone.utc)
    t = start; body = []
    for i, (x, y) in enumerate(pts):
        lat = lat0 + (y-cy)*k/111.32
        lon = lon0 + (x-cx)*k/(111.32*math.cos(math.radians(lat0)))
        if i: t += dt.timedelta(seconds=math.dist(pts[i-1], pts[i])*k/(19.0/3600))  # ~12 mph
        body.append(f'<trkpt lat="{lat:.6f}" lon="{lon:.6f}"><time>{t:%Y-%m-%dT%H:%M:%SZ}</time></trkpt>')
    open(out, "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="turkey" xmlns="http://www.topografix.com/GPX/1/1">\n<trk><name>Turkey Ride</name><type>cycling</type><trkseg>\n' + "\n".join(body) + '\n</trkseg></trk></gpx>\n')
    print(f"{out}: {len(body)} points, {length*k/1.609:.1f} mi, {(max(xs)-min(xs))*k:.1f} x {(max(ys)-min(ys))*k:.1f} km")
    return pts
if __name__ == "__main__":
    p = main()
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        plt.figure(figsize=(5,5)); plt.plot([a for a,b in p],[b for a,b in p],'-',lw=1.5,color='#b5541c'); plt.axis('equal'); plt.axis('off'); plt.savefig(sys.argv[4].replace('.gpx','.png') if len(sys.argv)>4 else 'turkey.png', dpi=120)
    except Exception as e: print("no preview:", e)
