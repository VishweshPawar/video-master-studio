"""Score of "I Trained at Noon" -> studio/sound/sheets/noon.json
The idea: her tune is four small notes (G, C, E, D) that stop one step above home. The king plays the same notes low, slow and in minor. A clock ticks whenever the sun is
moving. When the sun is gone the clock and the music stop. Nobody plays the missing fifth note, home (C), until "I trained at NOON", and then once more on the very last word.
Run again after every change of voice or shots: section lengths follow the real voice."""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio'); sys.path.insert(0, R + '/sound')
from timeline import Episode
ep = Episode(R + '/episodes/noon'); SEC, STAB, LOG = [], [], []
CH = dict(C=[48, 52, 55], Cm=[48, 51, 55], F=[41, 45, 48], G=[43, 47, 50], G7=[43, 47, 53], Am=[45, 48, 52], Dm=[50, 53, 57], Fm=[41, 44, 48], Ab=[44, 48, 51], Bb=[46, 50, 53], Em=[40, 43, 47])
TUNE, KING = (67, 72, 76, 74), (55, 60, 63, 62)
def sec(a, z, beats, notes, bpm=(50, 200), **k):
    d = ep.at(z) - ep.at(a); b = 60 * beats / d; LOG.append((a, z, round(d, 2), beats, round(b))); assert beats % 2 == 0
    if not bpm[0] <= b <= bpm[1]: print('TEMPO?', a, z, round(b))
    SEC.append(dict(style='score', **{'from': a, 'to': z}, bpm=round(b, 4), notes=[list(n) for n in notes if n[0] < beats], **k))
def hit(at, notes, gain=0): STAB.append(dict(at=at, kind='one_low', notes=[list(n) for n in notes], gain=gain))
def tune(ins, vel, t0=0, step=.5, up=0, n=TUNE, last=1.8): return [(t0 + i * step, x, m + up, (last if i == len(n) - 1 else .9) * step, vel) for i, m in enumerate(n) for x in ins]
def pad(ch, t, d, vel, ins='strings', up=12): return [(t, ins, m + up, d, vel) for m in CH[ch]]
def low(t, m, d=.6, vel=80): return (t, 'contrabass', m, d, vel)
def oom(chs, vel=78, t0=0, per=2): return [q for i, c in enumerate(chs) for q in [low(t0 + i * per, CH[c][0] - (12 if CH[c][0] > 47 else 0), .7, vel + 8)] + [(t0 + i * per + 1, 'pizz', m + 12, .3, vel - 18) for m in CH[c]]]
def clock(beats, vel=52, t0=0): return [(t0 + i / 2, 'xylo', 84 if i % 2 == 0 else 79, .12, vel if i % 2 == 0 else vel - 10) for i in range(int(beats * 2))]
def run8(t0, beats, ns, vel, bass, ins='spicc'): return [(t0 + i / 2, ins, ns[i % len(ns)], .2, vel if i % 4 == 0 else vel - 18) for i in range(beats * 2)] + [low(t0 + i, bass[i % len(bass)], .4, vel + 6) for i in range(beats)]
def drums(beats, vel, t0=0): return [(t0 + i, 'taiko', 48, .5, vel if i % 2 == 0 else vel - 14) for i in range(beats)]
def uke(t, ch, vel=74): return [(t + .05 * i, 'uke', m, .8, vel) for i, m in enumerate([q + 12 for q in CH[ch]] + [CH[ch][0] + 24])]
def harp(t, ns, vel=66, step=.25): return [(t + i * step, 'harp', m, .7, vel + 2 * i) for i, m in enumerate(ns)]
UP = (55, 60, 64, 67, 72, 76, 79, 84)
# 1 the shadow grows: her tune at once, every time the shadow doubles the tune gets bigger instruments
sec(0, 'L02-0.06', 6, oom(['C', 'F', 'G7'], 80) + tune(['marimba', 'pizz'], 84) + tune(['glock'], 50, up=12) + tune(['marimba', 'clarinet'], 82, 2, up=5) + harp(4, UP, 70) + drums(2, 76, 4) + pad('G', 4, 2, 56))
# 2 sunset: throw a house. noon: a spoon
sec('L02-0.06', 'L03-0.1', 4, run8(0, 4, [60, 67, 64, 67], 88, [36, 43, 41, 43]) + drums(4, 90) + tune(['horns'], 88, 0, 1, -12) + tune(['strings'], 74, 0, 1))
sec('L03-0.1', 'L04-0.12', 4, [(0, 'pizz', 67, .3, 74), (1, 'pizz', 72, .3, 70), (2.5, 'bassoon', 43, .35, 74), (3, 'bassoon', 42, .8, 78)] + clock(4, 40), (60, 230))
# 3 the sun is gone: a lullaby under the stars
sec('L04-0.12', 'L05-0.12', 8, tune(['celesta'], 62, 0, 1) + tune(['celesta'], 54, 4, 1, -2) + pad('Am', 0, 4, 38) + pad('F', 4, 4, 38) + [low(0, 45, 4, 56), low(4, 41, 4, 56)], (60, 190))
# 4 the king: the same tune, huge
sec('L05-0.12', 'L06-0.1', 6, tune(['horns'], 92, 0, 1, 0, KING) + tune(['bassoon'], 78, 0, 1, -12, KING) + [low(i, [36, 36, 39, 38, 36, 43][i], .6, 94) for i in range(6)] + drums(6, 88) + pad('Cm', 0, 4, 58, 'trem') + pad('G', 4, 2, 60, 'trem'), (80, 200))
sec('L06-0.1', 'L07-0.1', 6, clock(6, 62) + [low(0, 36, .5, 74), low(2, 39, .5, 74), low(4, 43, .5, 78)] + tune(['bassoon'], 70, 4, .5, -12, KING), (80, 200))
sec('L07-0.1', 'L08-0.12', 10, tune(['horns'], 84, 0, 1.5, 0, KING) + tune(['horns', 'strings'], 92, 6, .9, 5, KING, 1.4) + [low(i, [36, 36, 39, 38, 36, 34, 32, 32, 31, 31][i], .8, 86 + i) for i in range(10)] + pad('Cm', 0, 6, 54) + pad('Ab', 6, 2, 64) + pad('G', 8, 2, 70) + [(i, 'timp', 36 + 12 * (i % 2), .6, 78 + 2 * i) for i in range(6, 10)], (80, 200))
# 5 he got thirsty: a fat giant on tiptoe, then the river comes up like a carpet
sec('L08-0.12', 'L08.w5-0.05', 4, [(0, 'bassoon', 48, .5, 80), (1, 'bassoon', 51, .5, 78), (2, 'bassoon', 50, .5, 78), (3, 'bassoon', 43, .8, 82), low(0, 36), low(2, 43)], (80, 260))
sec('L08.w5-0.05', 'L09-0.05', 6, oom(['Cm', 'Fm', 'G'], 78) + harp(1, (48, 51, 55, 60, 63, 67, 72, 75, 79, 84), 68) + [(3.5 + i / 4, 'flute', m, .24, 66) for i, m in enumerate((84, 82, 80, 79, 77, 75, 74, 72))], (90, 230))
sec('L09-0.05', 'L11.e+0.02', 4, pad('Cm', 0, 4, 42, 'trem') + [low(0, 36, 4, 62), (2.6, 'horns', 55, 1.2, 62)], (50, 150))
# 6 my brother: four seconds, a drum roll and a very long flight
sec('L12-0.08', 'L12.w3-0.03', 4, uke(0, 'F', 70) + uke(2, 'F', 78) + uke(3, 'G', 78) + [low(0, 41), low(2, 41), low(3, 43)], (80, 260))
sec('L12.w3-0.03', 'L13-0.06', 4, [(i / 4, 'timp', 43, .2, 60 + 5 * i) for i in range(8)] + harp(2, (60, 64, 67, 72, 76, 79, 84, 88), 74) + [(2, 'taiko', 48, .5, 98), (2, 'horns', 55, .6, 92), low(2, 36, .8, 98)], (80, 260))
sec('L13-0.06', 'L14-0.12', 6, sum([uke(i, c, 76) for i, c in enumerate(('C', 'C', 'F', 'F', 'G', 'C'))], []) + [(3, 'flute', 79, .5, 62), (3.5, 'flute', 81, .5, 62), (4, 'flute', 83, .5, 62), (4.5, 'glock', 96, 1, 54), low(0, 36), low(2, 41), low(4, 43)], (80, 200))
# 7 my turn: one clarinet between giants
sec('L14-0.12', 'L15-0.12', 8, tune(['clarinet'], 70, 1, 1) + [(5, 'clarinet', 72, .9, 64), (6, 'clarinet', 67, 1.6, 64)] + pad('F', 0, 4, 38) + pad('G', 4, 4, 38) + [low(0, 41, 3, 58), low(4, 43, 3, 58)], (80, 200))
sec('L15-0.12', 'L15.w6-0.06', 4, run8(0, 4, [60, 67, 64, 67], 86, [36, 43, 41, 43]) + drums(4, 88) + tune(['horns'], 84, 0, 1, -12), (80, 260))
hit('L15.w8+0.05', [('pizz', 60, .3, 82), ('bassoon', 43, .4, 74)]); 
sec('L16-0.08', 'L18-0.12', 4, oom(['Am', 'F'], 74), (60, 190))
# 8 the idea: sunset music, stop, and noon is one tiny bell
sec('L18-0.12', 'L18.w5-0.06', 4, run8(0, 4, [57, 64, 60, 64], 84, [33, 40, 41, 43]) + drums(4, 84), (80, 260))
sec('L18.w5-0.06', 'L19-0.1', 4, pad('F', 0, 1.4, 50) + pad('G', 1.4, 2.6, 54) + tune(['celesta', 'pizz'], 70, 0, .7) + tune(['glock'], 48, 0, .7, 12) + [low(0, 41, 1.4, 64), low(1.4, 43, 2, 66)], (80, 260))
# 9 day one: the clock, and nothing moves
sec('L19-0.1', 'L20-0.06', 6, clock(6, 54) + [low(0, 36, .4, 66), (2, 'pizz', 67, .3, 66), (3, 'pizz', 67, .3, 68), (4, 'trem', 67, 1.6, 48)], (80, 230))
sec('L20-0.06', 'L21-0.1', 6, oom(['C', 'F', 'G7'], 72) + [(t, 'bassoon', m, .4, 72) for t, m in ((0, 60), (.5, 59), (1, 57), (2, 53), (2.5, 55), (3, 57), (4, 55), (5, 48))], (80, 230))
sec('L21-0.1', 'L21.w4-0.03', 4, clock(4, 52) + [(i / 2, 'trem', 60 + i, .55, 40 + 5 * i) for i in range(8)], (80, 330))
hit('L21.w4+0.02', [('glock', 91, 1.0, 66), ('celesta', 79, 1.0, 70), ('pizz', 55, .3, 80)]); hit('L22.w1', [('horns', 60, .7, 88), ('horns', 66, .7, 86), ('xylo', 90, .3, 74), ('contrabass', 36, .6, 90)])
sec('L23-0.06', 'L24-0.1', 12, sum([uke(i * 2, c, 74) for i, c in enumerate(('F', 'C', 'G', 'Am', 'F', 'G'))], []) + tune(['clarinet'], 70, 3, 1) + tune(['strings'], 58, 7, 1, 0) + [low(i * 2, m, 1.6, 66) for i, m in enumerate((41, 36, 43, 45, 41, 43))] + pad('F', 8, 2, 46) + pad('G', 10, 2, 48), (80, 200))
# 10 three years in five seconds: one more instrument family and a step up for every year
sec('L24-0.1', 'L24.w4-0.04', 4, oom(['C', 'F'], 78) + tune(['marimba', 'pizz'], 82, 0, .5) + [(3, 'xylo', 84, .3, 70)], (90, 330))
sec('L24.w4-0.04', 'L24.w8-0.04', 4, oom(['F', 'Bb'], 82) + tune(['marimba', 'clarinet'], 84, 0, .5, 5) + drums(4, 74) + [(3, 'bassoon', 41, .8, 82)], (90, 330))
sec('L24.w8-0.04', 'L25-0.04', 10, run8(0, 10, [60, 67, 64, 67], 88, [36, 43, 41, 43]) + drums(8, 90) + tune(['horns', 'strings'], 88, 0, 1) + pad('F', 4, 2, 62) + pad('G', 6, 4, 64) + harp(4, UP, 74), (90, 230))
hit('L29.w1+0.05', [('pizz', 67, .3, 78), ('pizz', 72, .3, 78), ('glock', 84, .8, 56), ('contrabass', 36, .5, 78)])
# 11 the hill
sec('L30-0.12', 'L30.w6-0.05', 6, [(i, 'timp', 36 + 12 * (i % 2), .5, 72) for i in range(6)] + tune(['clarinet'], 70, 0, 1) + pad('Cm', 0, 6, 48, 'trem') + [low(i, [36, 36, 39, 39, 41, 43][i], .7, 78) for i in range(6)], (80, 260))
sec('L30.w6-0.05', 'L31-0.06', 4, [(i, 'bassoon', [55, 51, 48, 43][i], .9, 78) for i in range(4)] + [low(i, [43, 39, 36, 31][i], .9, 82) for i in range(4)], (60, 260))
sec('L31-0.06', 'L33-0.06', 2, tune(['horns'], 80, 0, .5, 0, KING) + [low(0, 36, 2, 82)], (50, 260))
sec('L33-0.06', 'L35-0.1', 2, tune(['clarinet'], 66, 0, .45), (50, 260))
sec('L35-0.1', 'L36-0.1', 12, clock(12, 58) + pad('Cm', 0, 6, 42, 'trem') + pad('Ab', 6, 3, 46, 'trem') + pad('G', 9, 3, 52, 'trem') + [low(i * 2, m, 1.4, 70 + 2 * i) for i, m in enumerate((36, 36, 39, 32, 32, 31))] + [(10 + i / 4, 'timp', 43, .2, 50 + 5 * i) for i in range(8)], (90, 200))
# 12 the duel: every minute starts with the clock, then a bigger one of the same hunt
mn = [60, 63, 67, 63, 60, 65, 68, 65]
def minute(a, b, z, beats, vel, bass, up=0, extra=()):
    sec(a + '-0.1', b + '-0.05', 2, clock(2, 66) + [low(0, 36, 1.4, 78)], (60, 330))
    sec(b + '-0.05', z, beats, run8(0, beats, [m + up for m in mn], vel, [m + up for m in bass]) + drums(beats, vel) + list(extra), (100, 260))
minute('L36', 'L36.w2', 'L37-0.12', 8, 86, [36, 36, 39, 41], 0, tune(['horns'], 84, 0, 1, 0, KING) + tune(['flute', 'pizz'], 74, 5, .5, 0))
minute('L37', 'L37.w2', 'L37.w6-0.06', 4, 90, [38, 38, 41, 43], 2, tune(['horns'], 90, 0, 1, 2, KING))
sec('L37.w6-0.06', 'L38-0.05', 4, [(i, 'pizz', [62, 65, 69, 68][i], .3, 70) for i in range(4)] + [low(0, 38, .5, 72), low(2, 45, .5, 70)], (90, 260))
hit('L38.w0+0.4', [('uke', 65, .8, 70), ('uke', 69, .8, 70), ('uke', 72, .8, 70), ('glock', 89, .8, 48)])
sec('L40-0.1', 'L41-0.06', 6, clock(3, 68) + [low(i, [36, 36, 37, 38, 39, 41][i], .9, 80 + 3 * i) for i in range(6)] + [(i, 'trem', 60 + [0, 1, 3, 5, 7, 8][i], 1.05, 54 + 5 * i) for i in range(6)] + tune(['horns'], 90, 2, 1, 0, KING, 1.0), (80, 230))
sec('L41-0.06', 'L41.w9-0.05', 6, run8(0, 6, [m + 3 for m in mn], 96, [39, 39, 42, 44]) + drums(6, 96) + tune(['horns'], 96, 0, 1, 3, KING) + harp(4, (55, 60, 63, 67, 72, 75, 79, 84), 80), (100, 260))
sec('L41.w11-0.05', 'L42-0.06', 8, oom(['F', 'G', 'Am', 'F'], 72) + [(i / 2, 'flute', m, .45, 66) for i, m in enumerate((72, 77, 81, 84, 83, 79, 74, 71, 72, 76, 81, 76, 77, 72, 69, 65))] + pad('F', 0, 4, 48) + pad('Am', 4, 4, 48), (90, 230))
hit('L42.w0+0.05', [('clarinet', 67, .4, 62), ('glock', 84, .7, 46)])
sec('L44-0.06', 'L45-0.12', 2, [low(0, 36, 1.8, 90), (0, 'horns', 48, 1.8, 78), (0, 'horns', 51, 1.8, 78), (1, 'timp', 36 + 12, .7, 86)], (50, 230))
sec('L45-0.1', 'L45.w6-0.06', 4, clock(4, 62) + pad('Cm', 0, 4, 50, 'trem') + [low(0, 36, 4, 72), (1, 'clarinet', 67, 1, 56), (2, 'clarinet', 63, 1.6, 52)], (60, 230))
sec('L45.w6-0.06', 'L46-0.08', 10, tune(['horns', 'bassoon'], 94, 0, 1, 0, KING) + tune(['horns', 'strings'], 100, 4, 1.4, 5, KING, 1.2) + [low(i, [36, 36, 39, 38, 32, 32, 34, 34, 31, 31][i], .9, 90 + i) for i in range(10)] + drums(10, 90) + pad('Ab', 4, 4, 70, 'trem') + pad('G', 8, 2, 76, 'trem'), (90, 230))
# 13 the question: only the clock is left ... it slows down, and the sun takes it away
sec('L46-0.05', 'L48-0.05', 2, [low(0, 36, 2, 70)] + pad('Cm', 0, 2, 40, 'trem'), (40, 190))
sec('L48-0.05', 'L51-0.06', 6, clock(6, 58) + [low(0, 43, 6, 46)], (90, 230))
sec('L51-0.06', 'L52-0.35', 4, [(i / 2, 'harp', m, 1, 74 - 4 * i) for i, m in enumerate((84, 79, 75, 72, 67, 63, 60, 55))] + pad('Cm', 0, 4, 48) + [low(0, 36, 4, 66)] + [(t, 'xylo', 84, .12, v) for t, v in ((0, 54), (.8, 46), (1.9, 36))], (60, 230))
# 14 oh no
hit('L52-0.02', [('timp', 36 + 12, None, 88), ('contrabass', 36, 1.0, 96), ('horns', 48, .9, 68)]); hit('L52.w2-0.02', [('timp', 36 + 12, None, 92), ('contrabass', 32, 1.3, 98), ('horns', 44 + 12, 1.2, 74), ('trem', 75, 1.2, 50)])
sec('L52.w4-0.08', 'L53-0.08', 6, [(i, 'bassoon', [48, 47, 46, 45, 44, 43][i], .5, 74) for i in range(6)] + [(i + .5, 'pizz', m, .2, 54) for i in range(6) for m in (60, 63)] + [low(0, 36), low(2, 34), low(4, 32)], (80, 230))
sec('L53-0.08', 'L54-0.12', 4, [(i / 4, 'timp', 43, .2, 60 + 2 * i) for i in range(16)] + pad('Fm', 0, 2, 60, 'trem') + pad('G', 2, 2, 66, 'trem') + [low(0, 41, 2, 84), low(2, 43, 2, 88)], (80, 260))
sec('L54-0.12', 'L55-0.18', 10, sum([uke(i, c, 68) for i, c in ((0, 'C'), (2, 'F'), (4, 'C'), (6, 'F'), (8, 'G'))], []) + [(t, 'bassoon', m, .5, 70) for t, m in ((1, 60), (1.5, 62), (3, 57), (3.5, 55), (5, 60), (5.5, 64), (7, 57), (8, 55))] + pad('G', 8, 2, 40, 'trem') + [low(0, 36), low(4, 36), low(8, 43, 2)], (80, 230))
sec('L55-0.18', 'L55.e-0.02', 2, [(i / 4, 'spicc', 79 - 2 * i, .24, 78 + 3 * i) for i in range(8)] + [(0, 'horns', 56, 2, 90), (0, 'horns', 62, 2, 88), low(0, 38, 2, 96)] + [(i / 4, 'timp', 38 + 12, .2, 66 + 4 * i) for i in range(8)], (60, 230))
# 15 (nothing: "And then it stopped")  one eye opens on her tune, alone, note by note
sec('L57-0.1', 'L57.w5-0.05', 4, [(1, 'celesta', 67, 1, 56), (2.4, 'celesta', 72, 1.4, 58)] + [low(0, 43, 4, 40)], (60, 260))
sec('L57.w5-0.05', 'L57.w10-0.05', 4, [(0, 'celesta', 67, .9, 66), (1, 'celesta', 72, .9, 68), (2, 'celesta', 76, 1.8, 72)] + pad('F', 0, 2, 48) + pad('G', 2, 2, 56) + [low(0, 41, 2, 64), low(2, 43, 2, 70)], (60, 260))
sec('L58-0.06', 'L62-0.06', 4, pad('G', 0, 4, 34) + [low(0, 43, 4, 44)], (40, 190))
# 16 the last note at last: G on "I", C on "trained", E D held on "at", home on "noon"
sec('L62-0.06', 'L62.w3-0.03', 2, [(0, x, 67, .5, v) for x, v in (('piano', 72), ('strings', 66))] + [(.5, x, 72, .5, v) for x, v in (('piano', 76), ('strings', 72))] + [(1, x, 76, .5, v) for x, v in (('piano', 80), ('strings', 78), ('horns', 72))] + [(1.5, x, 74, .5, v) for x, v in (('piano', 84), ('strings', 84), ('horns', 78))] + pad('F', 0, 1, 54) + pad('G', 1, 1, 64) + [low(0, 41, 1, 74), low(1, 43, 1, 82)], (60, 260))
HOME = [('strings', 72, 1.3, 92), ('strings', 64, 1.3, 80), ('strings', 67, 1.3, 80), ('horns', 60, 1.3, 86), ('horns', 55, 1.3, 80), ('piano', 72, 1.5, 88), ('piano', 48, 1.5, 84), ('glock', 84, 1.5, 66), ('timp', 48, None, 88), ('contrabass', 36, 1.3, 96), ('harp', 84, 1.5, 78), ('harp', 79, 1.5, 74)]
hit('L62.w3-0.02', HOME)
# 17 the crown: tiptoe, a strain, and one finger
sec('L63-0.1', 'L63.w7-0.05', 4, oom(['C', 'F'], 70) + [(t, 'bassoon', m, .4, 70) for t, m in ((0, 60), (1, 59), (2, 57), (3, 53))], (80, 260))
sec('L63.w7-0.05', 'L63.w11-0.05', 2, [(0, 'trem', 60, 1, 54), (1, 'trem', 61, 1, 60), low(0, 36, 2, 70), (1, 'bassoon', 42, .9, 76)], (60, 260))
sec('L63.w11-0.05', 'L64-0.1', 4, tune(['pizz', 'glock'], 72, 0, .5, 12) + harp(2, UP, 60, .2) + [low(0, 43, .6, 70)], (80, 330))
# 18 the next day
sec('L64-0.1', 'L65-0.1', 10, sum([uke(i, c, 72) for i, c in ((0, 'C'), (1, 'C'), (2, 'F'), (3, 'F'), (4, 'G'), (5, 'G'), (6, 'Am'))], []) + tune(['clarinet'], 68, 2, 1) + [low(0, 36), low(2, 41), low(4, 43), low(6, 45, 1.6)] + tune(['bassoon'], 64, 7, .6, -12, KING), (90, 230))
sec('L65-0.1', 'L67-0.08', 4, pad('F', 0, 4, 40) + [(1, 'celesta', 72, 1, 48), (2, 'celesta', 69, 1.6, 46), low(0, 41, 4, 52)], (60, 230))
sec('L67-0.08', 'L68-0.05', 4, uke(0, 'F', 76) + uke(1, 'G', 76) + uke(2, 'G', 70) + tune(['celesta'], 66, 0, .75) + [(3, 'glock', 91, 1, 62), low(0, 41), low(1, 43)], (80, 260))
sec('L68-0.05', 'L69-0.08', 4, [(t, 'bassoon', m, .4, 76) for t, m in ((0, 60), (.5, 59), (1, 57), (2, 53), (3, 48))] + [low(0, 41), low(2, 43), low(3, 36)], (90, 260))
# 19 everybody, then only her
sec('L69-0.08', 'L69.w4-0.05', 4, run8(0, 4, [60, 67, 64, 67], 88, [36, 43, 41, 43]) + drums(4, 88) + pad('F', 0, 2, 64) + pad('G', 2, 2, 66) + [(0, 'horns', 60, 1.8, 78), (2, 'horns', 62, 1.8, 80)], (80, 260))
sec('L69.w4-0.05', 'L69.w8-0.03', 2, tune(['strings', 'piano'], 84, 0, .5, last=1) + tune(['glock'], 54, 0, .5, 12, last=1) + tune(['horns'], 74, 0, .5, -12, last=1) + pad('F', 0, 1, 60) + pad('G', 1, 1, 68) + [low(0, 41, 1, 82), low(1, 43, 1, 88)], (80, 330))
hit('L69.w8-0.02', HOME)
S = dict(music=dict(sections=SEC, stops=[], stabs=STAB), foley=[], replay=[], oncam=[], loop=True,
         silences=[dict([('from', 'L55.e+0.08'), ('to', 'L57-0.12'), ('amb', -14), ('why', 'the castle stops in the air')])])
json.dump(S, open(R + '/sound/sheets/noon.json', 'w')); [print(*q) for q in LOG]; print('warnings', ep.warn)
