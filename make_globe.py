"""Generate the original vector globe illustration. No external assets required."""
import math
from pathlib import Path

def project(lon, lat):
    a, b = math.radians(lon - 8), math.radians(lat)
    tilt = math.radians(15)
    x = math.cos(b) * math.sin(a)
    y = math.sin(b) * math.cos(tilt) - math.cos(b) * math.cos(a) * math.sin(tilt)
    z = math.sin(b) * math.sin(tilt) + math.cos(b) * math.cos(a) * math.cos(tilt)
    return 250 + 204*x, 250 - 204*y, z

def line(points):
    result, drawing = [], False
    for lon, lat in points:
        x,y,z = project(lon,lat)
        if z >= 0:
            result.append(f'{"L" if drawing else "M"}{x:.1f},{y:.1f}')
            drawing = True
        else:
            drawing = False
    return ' '.join(result)

lands = [
    [(-17,36),(-5,36),(10,37),(25,32),(34,30),(42,12),(51,11),(43,-12),(35,-23),(20,-35),(12,-30),(9,-10),(0,5),(-15,12),(-17,25)],
    [(-10,36),(-10,44),(-5,49),(5,51),(8,58),(19,70),(32,70),(28,58),(40,54),(47,48),(35,40),(25,41),(17,45),(12,42),(5,44)],
    [(30,70),(65,73),(100,75),(140,65),(150,50),(130,42),(120,30),(105,20),(100,7),(80,8),(68,24),(50,30),(40,40),(48,50)],
    [(-168,65),(-140,70),(-110,72),(-85,60),(-60,50),(-70,42),(-80,25),(-95,17),(-105,22),(-120,35),(-130,52)],
    [(-80,10),(-65,10),(-50,0),(-35,-8),(-45,-25),(-55,-40),(-70,-55),(-75,-25)],
]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 500"><defs><radialGradient id="o"><stop stop-color="#326484"/><stop offset=".72" stop-color="#20445e"/><stop offset="1" stop-color="#122b44"/></radialGradient><clipPath id="c"><circle cx="250" cy="250" r="204"/></clipPath></defs><circle cx="250" cy="250" r="218" fill="none" stroke="#628ca4" stroke-opacity=".4"/><circle cx="250" cy="250" r="204" fill="url(#o)" stroke="#77a2bb" stroke-width="1.4"/><g clip-path="url(#c)">']
for land in lands:
    pts = [project(*p) for p in land]
    if all(p[2] > 0 for p in pts):
        d = ' '.join(f'{"M" if i==0 else "L"}{p[0]:.1f},{p[1]:.1f}' for i,p in enumerate(pts))+' Z'
        parts.append(f'<path d="{d}" fill="#6c9a9b" stroke="#90b8b2" stroke-width="1"/>')
for lat in range(-75,90,15):
    parts.append(f'<path d="{line([(lon,lat) for lon in range(-180,181,2)])}" fill="none" stroke="#a5c8d5" stroke-opacity=".27" stroke-width=".8"/>')
for lon in range(-180,180,15):
    parts.append(f'<path d="{line([(lon,lat) for lat in range(-90,91,2)])}" fill="none" stroke="#a5c8d5" stroke-opacity=".27" stroke-width=".8"/>')
parts.append('</g><ellipse cx="250" cy="250" rx="245" ry="72" transform="rotate(-26 250 250)" fill="none" stroke="#e46d65" stroke-opacity=".7" stroke-width="1.5" stroke-dasharray="5 5"/><circle cx="66" cy="344" r="4" fill="#ff8273"/></svg>')
Path('globe.svg').write_text(''.join(parts), encoding='utf-8')
