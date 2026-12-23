"""Пролёт чёрной дыры в 10 Солнц через Солнечную систему: полный расчёт одного сценария (Солнце, дыра, восемь планет, Луна).

python -P src/analiz/chyornaya_dyra.py vybor                 # подобрать типичный пролёт (Земля остаётся у Солнца)
python -P src/analiz/chyornaya_dyra.py mnogo 1 0.3 12 1000 1  # ось планеты, пролёт от и до, прогонов, зерно
python -P src/analiz/chyornaya_dyra.py film f0 inc om ug q   # расписать его по дням для сценария
День 365 — дыра ближе всего к Солнцу; единицы: а. е., годы, массы Солнца.
"""
import sys, math
import numpy as np

GM, M, V = 4*math.pi**2, 10., 29.05
MASSY = {'Меркурий': 1.66e-7, 'Венера': 2.45e-6, 'Земля': 3.0e-6, 'Марс': 3.2e-7, 'Юпитер': 9.55e-4, 'Сатурн': 2.86e-4, 'Уран': 4.37e-5, 'Нептун': 5.15e-5}
OSI = {'Меркурий': .387, 'Венера': .723, 'Земля': 1., 'Марс': 1.524, 'Юпитер': 5.203, 'Сатурн': 9.58, 'Уран': 19.2, 'Нептун': 30.07}


def polyot(q, inc, om, ug, D0):
    """Положение и скорость дыры относительно Солнца на расстоянии D0 до сближения."""
    mu = GM*(1+M); b = q*math.sqrt(1+2*mu/(q*V*V))
    n = np.array([math.sin(inc)*math.cos(om), math.sin(inc)*math.sin(om), math.cos(inc)])
    s = np.cross(n, [0.3, 0.5, 0.81]); s /= np.linalg.norm(s); s = s*math.cos(ug)+np.cross(n, s)*math.sin(ug)
    return -D0*n+b*s, V*math.sqrt(1+2*mu/(D0*V*V))*n


def vybor(N=1500, q0=2.4):
    rnd = np.random.default_rng(11); mu = GM*(1+M); D0 = 40.
    q = rnd.uniform(2.2, 2.6, N); inc = np.arccos(rnd.uniform(-1, 1, N)); om, ug, f0 = (rnd.uniform(0, 2*math.pi, N) for _ in range(3))
    rb, vb = (np.array(x) for x in zip(*[polyot(*a, D0) for a in zip(q, inc, om, ug)]))
    re = np.stack([np.cos(f0), np.sin(f0), 0*f0], 1); ve = 2*math.pi*np.stack([-np.sin(f0), np.cos(f0), 0*f0], 1)

    def acc(rb, re):
        Rb = np.linalg.norm(rb, axis=1)[:, None]; Re = np.linalg.norm(re, axis=1)[:, None]; d = re-rb; Rd = np.linalg.norm(d, axis=1)[:, None]
        return -mu*rb/Rb**3, -GM*re/Re**3-GM*M*d/Rd**3-GM*M*rb/Rb**3
    t, dt, bl = 0., 0.0008, np.full(N, 1e9)
    while t < 2*D0/V:
        a1, e1 = acc(rb, re); r2, x2, v2, w2 = rb+vb*dt/2, re+ve*dt/2, vb+a1*dt/2, ve+e1*dt/2
        a2, e2 = acc(r2, x2); r3, x3, v3, w3 = rb+v2*dt/2, re+w2*dt/2, vb+a2*dt/2, ve+e2*dt/2
        a3, e3 = acc(r3, x3); r4, x4, v4, w4 = rb+v3*dt, re+w3*dt, vb+a3*dt, ve+e3*dt
        a4, e4 = acc(r4, x4)
        rb, re = rb+dt/6*(vb+2*v2+2*v3+v4), re+dt/6*(ve+2*w2+2*w3+w4); vb, ve = vb+dt/6*(a1+2*a2+2*a3+a4), ve+dt/6*(e1+2*e2+2*e3+e4)
        bl = np.minimum(bl, np.linalg.norm(re-rb, axis=1)); t += dt
    R = np.linalg.norm(re, axis=1); E = (ve**2).sum(1)/2-GM/R; h = np.linalg.norm(np.cross(re, ve), axis=1)
    A = np.where(E < 0, -GM/(2*E), np.nan); ek = np.sqrt(np.maximum(0, 1+2*E*h*h/GM**2)); sv = E < 0
    print(f'пролёт 2,2–2,6 а. е.: выброшена {100*(~sv).mean():.0f} %, год медиана {12*np.median(A[sv]**1.5):.1f} мес, вытянутость {np.median(ek[sv]):.2f}, ближе всего к Земле медиана {np.median(bl):.2f} а. е.')
    och = np.abs(A-1.095)+np.abs(ek-0.45)+0.15*np.abs(bl-1.6)+np.where(sv, 0, 9)
    for i in np.argsort(np.nan_to_num(och, nan=99))[:6]:
        print(f'f0={f0[i]:.4f} inc={inc[i]:.4f} om={om[i]:.4f} ug={ug[i]:.4f} q={q[i]:.4f} | год {12*A[i]**1.5:.2f} мес, {A[i]*(1-ek[i]):.2f}–{A[i]*(1+ek[i]):.2f} а. е., дыра до Земли {bl[i]:.2f}')


def mnogo(osj=1., q1=0.3, q2=12., N=1000, zerno=1):
    """Много пролётов сразу: что станет с планетой на расстоянии osj от Солнца (остальные планеты не мешают)."""
    rnd = np.random.default_rng(zerno); mu = GM*(1+M); D0 = 60.
    q = rnd.uniform(q1, q2, N); inc = np.arccos(rnd.uniform(-1, 1, N)); om, ug, f0 = (rnd.uniform(0, 2*math.pi, N) for _ in range(3))
    rb, vb = (np.array(x) for x in zip(*[polyot(*a, D0) for a in zip(q, inc, om, ug)]))
    re = osj*np.stack([np.cos(f0), np.sin(f0), 0*f0], 1); ve = 2*math.pi/math.sqrt(osj)*np.stack([-np.sin(f0), np.cos(f0), 0*f0], 1)

    def acc(rb, re):
        Rb = np.linalg.norm(rb, axis=1)[:, None]; Re = np.linalg.norm(re, axis=1)[:, None]; d = re-rb; Rd = np.linalg.norm(d, axis=1)[:, None]
        return -mu*rb/Rb**3, -GM*re/np.maximum(Re, 2e-3)**3-GM*M*d/np.maximum(Rd, 1e-3)**3-GM*M*rb/Rb**3
    t, bl = 0., np.full(N, 1e9)
    while t < 2*D0/V:
        dt = 0.0008 if abs(t-D0/V) < 0.6 else 0.003*max(1, osj**1.5/3) if osj > 3 else 0.0016
        a1, e1 = acc(rb, re); r2, x2, v2, w2 = rb+vb*dt/2, re+ve*dt/2, vb+a1*dt/2, ve+e1*dt/2
        a2, e2 = acc(r2, x2); r3, x3, v3, w3 = rb+v2*dt/2, re+w2*dt/2, vb+a2*dt/2, ve+e2*dt/2
        a3, e3 = acc(r3, x3); r4, x4, v4, w4 = rb+v3*dt, re+w3*dt, vb+a3*dt, ve+e3*dt
        a4, e4 = acc(r4, x4)
        rb, re = rb+dt/6*(vb+2*v2+2*v3+v4), re+dt/6*(ve+2*w2+2*w3+w4); vb, ve = vb+dt/6*(a1+2*a2+2*a3+a4), ve+dt/6*(e1+2*e2+2*e3+e4)
        bl = np.minimum(bl, np.linalg.norm(re-rb, axis=1)); t += dt
    R = np.linalg.norm(re, axis=1); E = (ve**2).sum(1)/2-GM/R; h = np.linalg.norm(np.cross(re, ve), axis=1)
    A = np.where(E < 0, -GM/(2*E), np.nan); ek = np.sqrt(np.maximum(0, 1+2*E*h*h/GM**2)); per = A*(1-ek)
    s = f'ось {osj}, пролёт {q1}-{q2}, прогонов {N}: выброшена {100*(E >= 0).mean():.1f} %; ближе всего к дыре {bl.min()*1.496e8:.0f} км; в Солнце (перигелий < 0,0047) {int(np.nansum(per < 0.0047))}'
    for lo, hi in ((.3, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 12)):
        m = (q >= lo) & (q < hi)
        if m.sum() > 20: s += f' | {lo}-{hi}: {100*(E[m] >= 0).mean():.0f} %'
    print(s)


def luny(f0, inc, om, ug, q, fyu=5.1):
    """Юпитер и четыре его большие луны во время пролёта: кого дыра сорвёт (Солнце, дыра, Юпитер, луны)."""
    LUNY = {'Ио': .002819, 'Европа': .004486, 'Ганимед': .007155, 'Каллисто': .012585}; mj = MASSY['Юпитер']; nach = 40.
    itog = []
    for faza in range(12):
        m = np.array([1., M, mj, 1e-12, 1e-12, 1e-12, 1e-12]); x = np.zeros((7, 3)); u = np.zeros((7, 3)); x[1], u[1] = polyot(q, inc, om, ug, nach)
        x[2] = 5.203*np.array([math.cos(fyu), math.sin(fyu), 0]); u[2] = 2*math.pi/math.sqrt(5.203)*np.array([-math.sin(fyu), math.cos(fyu), 0])
        t, sv, bl, kogda = 0., False, 9., 0.

        def usk(x):
            d = x[None]-x[:, None]; r = (d**2).sum(2); np.fill_diagonal(r, 1.); r = r**-1.5; np.fill_diagonal(r, 0.); return GM*np.einsum('ij,ijk,j->ik', r, d, m)
        x[3:] = x[2]+np.array([[50.+k, 0, 0] for k in range(4)]); u[3:] = 0; a = usk(x); bliz = None
        while True:
            dj = np.linalg.norm(x[1]-x[2])
            if not sv and dj < 1.2:                                             # луны ставим на места за недели до сближения
                for k, (i, r) in enumerate(LUNY.items()):
                    f = faza*0.5236+k*2.1; x[3+k] = x[2]+r*np.array([math.cos(f), math.sin(f), 0]); u[3+k] = u[2]+math.sqrt(GM*mj/r)*np.array([-math.sin(f), math.cos(f), 0])
                sv = True; a = usk(x)
            dt = 1/365.25/200 if sv else 1/365.25/6
            u += a*dt/2; x += u*dt; a = usk(x); u += a*dt/2; t += dt
            if dj < bl: bl, bliz = dj, t
            if sv and dj > 1.2 and t > bliz+0.02: break
            if t > 3: break
        s = []
        for k, i in enumerate(LUNY):
            r, v = x[3+k]-x[2], u[3+k]-u[2]; E = v@v/2-GM*mj/np.linalg.norm(r); s.append(f'{i} '+('осталась' if E < 0 else 'СОРВАНА'))
        itog.append(', '.join(s))
    chto = {i: sum(f'{i} СОРВАНА' in s for s in itog) for i in LUNY}
    print(f'Юпитер в фазе {fyu}: дыра ближе всего {bl:.3f} а. е. = {bl*149.6:.1f} млн км; из 12 положений лун сорвано: '+', '.join(f'{i} {n}' for i, n in chto.items())+' | только Каллисто: '+str([k for k, s in enumerate(itog) if s.count('СОРВАНА') == 1 and 'Каллисто СОРВАНА' in s]))


def film(f0, inc, om, ug, q):
    imena = list(OSI); D0 = 40.; nz = len(imena)
    fazy = {'Меркурий': 1., 'Венера': 4., 'Марс': 2.2, 'Юпитер': 5.59, 'Сатурн': 0.9, 'Уран': 3.3, 'Нептун': 5.9, 'Земля': f0}
    m = np.array([1., M]+[MASSY[i] for i in imena]+[3.69e-8])
    x = np.zeros((nz+3, 3)); u = np.zeros((nz+3, 3)); x[1], u[1] = polyot(q, inc, om, ug, D0)
    for k, i in enumerate(imena):
        a, f = OSI[i], fazy[i]; x[k+2] = [a*math.cos(f), a*math.sin(f), 0]; u[k+2] = 2*math.pi/math.sqrt(a)*np.array([-math.sin(f), math.cos(f), 0])
    z = imena.index('Земля')+2; x[-1] = x[z]+[0.00257, 0, 0]; u[-1] = u[z]+[0, math.sqrt(GM*3.04e-6/0.00257), 0]
    x0, u0, m0 = np.delete(x, 1, 0), np.delete(u, 1, 0), np.delete(m, 1)                 # та же система без дыры

    def usk(x, m):
        d = x[None]-x[:, None]; r = (d**2).sum(2); np.fill_diagonal(r, 1.); r = r**-1.5; np.fill_diagonal(r, 0.); return GM*np.einsum('ij,ijk,j->ik', r, d, m)
    dt, t, ist = 1/365.25/12, 0., []
    a, a0 = usk(x, m), usk(x0, m0); posle = None
    while True:
        u += a*dt/2; x += u*dt; a = usk(x, m); u += a*dt/2; u0 += a0*dt/2; x0 += u0*dt; a0 = usk(x0, m0); u0 += a0*dt/2; t += dt
        ist.append((t, x.copy(), x0.copy(), u.copy()))
        rb = np.linalg.norm(x[1]-x[0])
        if posle is None and len(ist) > 2 and rb > np.linalg.norm(ist[-2][1][1]-ist[-2][1][0]): posle = ist[-2][0]
        if posle and t > posle+3.2: break
    den = lambda tt: 365+(tt-posle)*365.25
    print(f'\nближе всего к Солнцу {min(np.linalg.norm(s[1][1]-s[1][0]) for s in ist):.2f} а. е.')
    D = {round(den(s[0]), 2): s for s in ist}; dni = np.array(list(D))
    vz = lambda n: D[dni[np.argmin(abs(dni-n))]]
    for r, i in ((30.07, 'Нептуна'), (19.2, 'Урана'), (9.58, 'Сатурна'), (5.2, 'Юпитера'), (3., '3 а. е.')):
        n = next(d for d, s in D.items() if np.linalg.norm(s[1][1]-s[1][0]) <= r); print(f'дыра на расстоянии {i}: день {n:.0f}')
    print('день | дыра–Солнце | дыра–Земля | прилив дыры к лунному | кольцо, угл. сек. (радиус) | Солнце–Земля | Солнце шире в | тепло × | сдвиг на небе, град: Марс Юпитер Сатурн Уран Нептун | Луна, тыс. км')
    ug_ = lambda p, q_: math.degrees(math.acos(max(-1, min(1, float(np.dot(p, q_)/np.linalg.norm(p)/np.linalg.norm(q_))))))
    for n in [1, 30, 60, 100, 137, 180, 200, 230, 256, 270, 290, 300, 305, 310, 313, 316, 320, 325, 330, 335, 340, 345, 350, 355, 358, 360, 362, 364, 365, 366, 368, 370, 375, 380, 390, 400, 420, 440, 460, 480, 520, 560, 600, 650, 700, 750, 800, 850, 900]:
        _, p, p0, _u = vz(n); dz = np.linalg.norm(p[1]-p[z]); r = np.linalg.norm(p[z]-p[0])
        sdv = [ug_(p[imena.index(i)+2]-p[z], p0[imena.index(i)+1]-p0[z-1]) for i in ('Марс', 'Юпитер', 'Сатурн', 'Уран', 'Нептун')]
        print(f'{n:4} | {np.linalg.norm(p[1]-p[0]):6.2f} | {dz:6.2f} | {M/dz**3/(3.69e-8/0.00257**3):7.2f} | {math.degrees(math.sqrt(2*59/2/1/(dz*1.496e8)))*3600:6.0f} | {r:5.2f} | {1/r:4.2f} | {1/r**2:4.2f} | '+' '.join(f'{s:6.2f}' for s in sdv)+f' | {np.linalg.norm(p[-1]-p[z])*1.496e5:5.0f}')
    _, p, _, u1 = ist[-1]
    for k, i in enumerate(imena):
        r, v = p[k+2]-p[0], u1[k+2]-u1[0]; E = v@v/2-GM/np.linalg.norm(r); h = np.linalg.norm(np.cross(r, v))
        if E < 0: A = -GM/2/E; ek = math.sqrt(max(0, 1+2*E*h*h/GM**2)); print(f'{i}: осталась, {A*(1-ek):.2f}–{A*(1+ek):.2f} а. е., год {A**1.5:.2f} (был {OSI[i]**1.5:.2f})')
        else: print(f'{i}: ВЫБРОШЕНА, {math.sqrt(2*E)*4.74:.1f} км/с')
    rz = [(den(s[0]), np.linalg.norm(s[1][z]-s[1][0])) for s in ist if den(s[0]) > 366]; rr = np.array(rz)
    lok = [(d, r, 'ближе') for (d, r), a_, b_ in zip(rr[1:-1], rr[:-2, 1], rr[2:, 1]) if r < a_ and r < b_]+[(d, r, 'дальше') for (d, r), a_, b_ in zip(rr[1:-1], rr[:-2, 1], rr[2:, 1]) if r > a_ and r > b_]
    print('крайние точки новой орбиты:', '; '.join(f'день {d:.0f}: {r:.2f} а. е. ({s} всего)' for d, r, s in sorted(lok)))
    per = [d for d, r, s in sorted(lok) if s == 'ближе']
    if len(per) > 1:
        g = rr[(rr[:, 0] >= per[0]) & (rr[:, 0] < per[1])]; sh = g[1, 0]-g[0, 0]; print(f'новый год {per[1]-per[0]:.0f} дней; из них ближе Венеры (<0,723) {sh*(g[:, 1] < .723).sum():.0f}, ближе 1 а. е. {sh*(g[:, 1] < 1).sum():.0f}, дальше 1 {sh*(g[:, 1] >= 1).sum():.0f}, дальше 1,38 (как Марс) {sh*(g[:, 1] > 1.38).sum():.0f}')
    for i in ('Марс', 'Юпитер', 'Сатурн', 'Уран', 'Нептун'):
        k = imena.index(i)+2; d, n = min((np.linalg.norm(s[1][k]-s[1][1]), den(s[0])) for s in ist); print(f'дыра ближе всего к планете {i}: {d:.2f} а. е. на день {n:.0f}')
    print(f'Солнце получило толчок {np.linalg.norm(u1[0])*4.74:.1f} км/с')


if __name__ == '__main__':
    {'vybor': vybor, 'mnogo': lambda *a: mnogo(float(a[0]), float(a[1]), float(a[2]), int(a[3]), int(a[4])), 'film': lambda *a: film(*map(float, a)), 'luny': lambda *a: luny(*map(float, a))}[sys.argv[1]](*sys.argv[2:])
