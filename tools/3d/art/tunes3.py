"""The crazy golf's tune (24 Dec): Jolly Old Saint Nicholas (American, 1870s, long out of copyright) as a gentle bossa nova, the sort of thing
you'd hear in a very smart lift. Arranged from scratch, played by FluidR3. Goes round without a join.  python3 tunes3.py"""
import sys, os; sys.argv = ['x', 'none']; HERE = os.path.dirname(os.path.abspath(__file__))
src = open(HERE + '/tunes.py').read(); exec(compile(src[:src.rindex("if sys.argv[1:2]")], 'tunes', 'exec')); OUT = HERE + '/../../../3d/golfset/'
s = Song(126, {0: (11, 104, 70, 60), 1: (73, 96, 54, 70), 2: (24, 92, 44, 45), 3: (32, 104, 64, 25), 4: (48, 40, 64, 80), 5: (45, 78, 84, 50), 9: (0, 92, 64, 40)})
A = 'E5:1 E5:.5 E5:1 E5:1.5 | D5:1 D5:.5 D5:2.5 | C5:1 C5:.5 C5:1 C5:1.5 | E5:3 r:1 | A4:1 A4:.5 A4:1 A4:1.5 | G4:1 G4:.5 C5:2.5 | D5:1 C5:.5 D5:1 E5:1.5 | '
M = A + 'D5:3.5 r:.5 | ' + A + 'C5:3 r:1'
F1 = {3: 'r:1 G5:.5 B5:.5 E6:.5 D6:.5 B5:1', 7: 'r:1.5 D6:.5 B5:.5 G5:.5 F5:1', 11: 'r:1 G5:.5 Bb5:.5 E6:.5 D6:.5 C6:1', 15: 'r:1 E5:.5 G5:.5 A5:.5 C6:.5 D6:1'}
H = ['CM7', 'G9', 'Am7', 'Em7', 'FM7', 'C6', 'D9', 'G7', 'CM7', 'G9', 'Am7', 'C7', 'FM7', 'C6', 'G7', 'C6']
H2 = ['FM7', 'FM7', 'Em7', 'Am7', 'Dm7', 'G7', 'CM7', 'C7']; B2 = 'A5:1.5 G5:.5 F5:.5 E5:1.5 | r:.5 C5:.5 E5:.5 A5:1.5 G5:1 | G5:1.5 F5:.5 E5:.5 D5:1.5 | r:.5 C5:.5 E5:.5 C6:2.5 | A5:1.5 A5:.5 G5:.5 F5:1.5 | B4:.5 D5:.5 F5:.5 A5:1 G5:1.5 | E5:3.5 r:.5 | r:.5 E5:.5 G5:.5 Bb5:.5 C6:2'
bar = 0
def comp(ch, at, b, lv):
    k = C(ch); v = voice(k, 55)
    for q in ((0, 1, 2.5, 3.5) if b % 2 == 0 else (.5, 1.5, 3)): [s.n(2, at + q, .42, n, .50) for n in v]
    r = (k[0] - 36) % 12 + 36; f = r + (6 if 'dim' in ch else 7); f = f if f < 48 else f - 12
    s.n(3, at, 1.4, r, .78); s.n(3, at + 1.5, .45, r, .55); s.n(3, at + 2, 1.4, f, .72); s.n(3, at + 3.5, .45, f, .55)
    [s.n(4, at, 3.9, n + 12, .42) for n in v]
    s.pat(b, {SHAK: 'o.o.x.o.o.o.x.o.', RIM: 'x..x..x...x..x..' if b % 2 == 0 else '..x.x..x..x..x..', KICK: 'o.....o.o.....o.', SLEIGH: '....o.......o...'}, v=.62)
    if lv: [s.n(5, at + q, .2, v[i % len(v)] + 12, .52) for i, q in enumerate((0, .75, 1.5, 2.5, 3.25))]
for i, c in enumerate(H): comp(c, bar * 4 + i * 4, bar + i, 0)
s.line(0, 0, M, .74, 0, leg=1.25); [s.line(0, b * 4, x, .46, 0, leg=1.3) for b, x in F1.items() if b != 15]; bar += 16
for i, c in enumerate(H2): comp(c, bar * 4 + i * 4, bar + i, 0)
s.line(1, bar * 4, B2, .72, 0, leg=.96); bar += 8
for i, c in enumerate(H): comp(c, bar * 4 + i * 4, bar + i, 1)
s.line(1, bar * 4, M, .70, 12, leg=.94); [s.line(0, bar * 4 + b * 4, x, .56, 0, leg=1.3) for b, x in F1.items()]; bar += 16
secs = bar * 4 * s.B; y = s.render('golf', secs, loop=True, lufs=-20); print('loop', round(secs, 3)); save('tune', np.vstack([y, y[:int(.6 * SR)]]), '96k')
