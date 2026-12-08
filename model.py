CUTOFF = 141.8
SEPARATION = 152.3

MASS = 29_982.0          # кг
FLOW = 152.2             # кг/с
THRUST = 350_790.0       # Н, значение у земли
G = 9.80665              # м/с^2

def forward_vertical(dt=1.0):
    t, h, v, mass = 0.0, 0.0, 0.0, MASS
    rows = [(t,h,v,mass)]
    while t < CUTOFF:
        d = min(dt, CUTOFF-t)
        v_mid = v + d/2*(THRUST/mass-G)
        m_mid = mass - d/2*FLOW
        h += d*v_mid
        v += d*(THRUST/m_mid-G)
        mass -= d*FLOW
        t += d
        rows.append((t,h,v,mass))
    for stop in (SEPARATION, t+v/G):
        while t < stop:
            d = min(dt, stop-t)
            h += v*d - G*d*d/2
            v -= G*d
            t += d
            rows.append((t,h,v,None))
    return rows


rows = forward_vertical()
print('Событие                  Время, с   Высота, км   Скорость, м/с')
for t, h, v, _ in rows:
    if t == CUTOFF:
        event = 'Отсечка двигателя'
    elif t == SEPARATION:
        event = 'Отделение капсулы'
    elif t == rows[-1][0]:
        event = 'Апогей'
    else:
        continue
    print(f'{event:22} {t:9.2f} {h/1000:12.3f} {v:15.2f}')
