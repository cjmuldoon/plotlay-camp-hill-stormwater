"""Recount the showcase's pipe and storm numbers without Plotlay: Manning's formula for each pipe in data/run.csv running
full, and the 30-minute bursts against the 600 mm pipe by the time-area method with a straight-line time-area diagram
(for steady rain its peak is the rational method's, Q = C i A / 360 in m3/s with i in mm/h and A in ha).
python3 scripts/check_numbers.py   (from the repository's top folder; standard library only)"""
import csv, math, json

def manning_full(dia_m, grade_pc, n=0.013):
    area = math.pi * dia_m ** 2 / 4
    radius = dia_m / 4
    v = (1 / n) * radius ** (2 / 3) * math.sqrt(grade_pc / 100)
    return v * area * 1000, v

print('Pipes running full (Manning, n 0.013):')
for r in csv.DictReader(open('data/run.csv')):
    if not r['grade_pc']:
        print(f"  {r['asset']}: {r['diameter_mm']} mm, levels not known at one end")
        continue
    q, v = manning_full(int(r['diameter_mm']) / 1000, float(r['grade_pc']))
    print(f"  {r['asset']}: {r['diameter_mm']} mm at {float(r['grade_pc']):.2f}%: {q:.0f} L/s at {v:.2f} m/s (file says {r['full_capacity_ls']})")

N = json.load(open('data/numbers.json'))
A, C, tc = N['catchment']['area_ha'], N['catchment']['c'], N['catchment']['tc_min']
cap = N['pipe']['capacity_ls']

def burst(depth_mm, duration=30, step=1 / 60):
    """Flow every second: rain at an even rate for `duration` minutes over a catchment that responds linearly over tc."""
    i = depth_mm / duration * 60                 # mm/h
    peak = C * i * A / 360 * 1000                # L/s
    t, out = 0.0, []
    while t <= duration + tc:
        rise = min(t, tc) / tc
        fall = max(0.0, (t - duration)) / tc
        out.append((t, peak * max(0.0, min(rise, 1 - fall) if t > duration else rise)))
        t += step
    return peak, out

print(f'\nThe 600 mm pipe takes {cap} L/s full; catchment {A} ha, C {C}, time of concentration {tc} min:')
for name, depth in (('50% AEP', 31.0), ('10% AEP', 49.8), ('2% AEP', 66.8)):
    peak, s = burst(depth)
    over = sum(max(0.0, q - cap) for _, q in s) * 1.0 / 1000      # one-second steps, L to m3
    full = next((t for t, q in s if q >= cap), None)
    words = f'full after {full:.1f} min, {over:.0f} m3 over the ground' if full is not None else 'stays inside the pipe'
    print(f'  {name}, {depth} mm in 30 min: peak {peak:.0f} L/s, {words}')
