"""Score, wind and flashback sound of "Nine Mountains, and She Counts Ten" -> studio/sound/sheets/nine.json
The idea: the herd has nine bells, so the tune has nine notes and hangs on the leading note. The tenth note (the home note) is heard only when somebody counts ten.
Run again after every change of voice or shots: section lengths follow the real voice."""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio'); sys.path.insert(0, R + '/sound')
from timeline import Episode
ep = Episode(R + '/episodes/nine'); SEC, STAB, LOG = [], [], []
TUNE = [69, 74, 76, 78, 79, 78, 76, 71, 73]; TEN = 74; RH = [0, 1, 2, 2.5, 3, 4, 5, 6, 7]                  # nine bells ... and the tenth on beat 8
CH = dict(D=[50, 54, 57], Dm=[50, 53, 57], A7=[45, 49, 55], G=[43, 47, 50], Bm=[47, 50, 54], Gm=[43, 46, 50], A=[45, 49, 52], Bb=[46, 50, 53], Em=[40, 43, 47])
def sec(a, z, beats, notes, bpm=(50, 190), **k):
    d = ep.at(z) - ep.at(a); b = 60 * beats / d; LOG.append((a, z, round(d, 2), beats, round(b))); assert beats % 2 == 0
    if not bpm[0] <= b <= bpm[1]: print('TEMPO?', a, z, round(b))
    SEC.append(dict(style='score', **{'from': a, 'to': z}, bpm=round(b, 4), notes=[list(n) for n in notes if n[0] < beats], **k))
def hit(at, notes, gain=0): STAB.append(dict(at=at, kind='one_low', notes=[list(n) for n in notes], gain=gain))
def tune(ins, vel, t0=0, step=1.0, up=0, n=9, dur=.9): return [(t0 + RH[i] * step, x, TUNE[i] + up, dur * step, vel) for i in range(n) for x in ins]
def pad(ch, t, d, vel, ins='strings', up=12): return [(t, ins, m + up, d, vel) for m in CH[ch]]
def oom(chs, vel=78, t0=0, per=2, bass='contrabass'):                      # heavy feet: bass on the beat, two soft plucks after it
    o = []
    for i, c in enumerate(chs):
        t = t0 + i * per; o += [(t, bass, CH[c][0] - (12 if CH[c][0] > 47 else 0), .7, vel + 8)] + [(t + 1, 'pizz', m + 12, .3, vel - 18) for m in CH[c]] + ([(t + 1, 'bassoon', CH[c][1] if CH[c][1] < 55 else CH[c][1] - 12, .3, vel - 14)] if i % 2 else [])
    return o
# 1 the herd comes home: slow heavy feet, the bell tune, and a hole where the tenth note should be
sec(0, 'L04-0.1', 12, oom(['D', 'D', 'A7', 'D', 'G', 'A7'], 80) + tune(['marimba'], 80, 0, 1) + tune(['glock'], 50, 0, 1, 12) + [(9, 'bassoon', 50, .4, 72), (9.5, 'bassoon', 49, .4, 66), (10, 'bassoon', 45, .8, 78)])
for w, m in (('L02', 71), ('L02.w1', 73), ('L02.w2', 74)): hit(w, [('celesta', m + 12, 1.0, 82), ('marimba', m, .5, 80)] + ([('harp', 62, 1.2, 80), ('harp', 66, 1.2, 70)] if m == 74 else []))      # her counting plays the last three bells: eight, nine, ten
# 2 sun, wind, postcard
sec('L04-0.1', 'L04.w4-0.12', 2, pad('G', 0, 2, 58) + [(0, 'clarinet', 74, 1, 62), (1, 'clarinet', 69, 1, 56)], (40, 190))
sec('L04.w4-0.12', 'L04.w7-0.12', 2, pad('Dm', 0, 2, 74, 'trem', 12) + [(0, 'timp', 38, 1, 88), (0, 'contrabass', 38, 1.8, 96), (0, 'trem', 80, 2, 60)], (40, 200))
sec('L04.w7-0.12', 'L05-0.12', 4, [(t + .06 * i, 'uke', m, .5, 84) for t in (0, 1.5, 2.5) for i, m in enumerate((55, 59, 62, 67))] + [(0, 'marimba', 79, .4, 74), (.5, 'marimba', 76, .4, 70), (1, 'marimba', 74, .4, 72), (1.5, 'marimba', 71, .8, 76), (3, 'glock', 83, .8, 48)], (60, 230))
# 3 him and her
sec('L05-0.12', 'L07-0.1', 8, oom(['D', 'G', 'D', 'A7'], 70) + [(RH[i] * 1.0, 'clarinet', TUNE[i], .9, 66) for i in range(7)] + pad('D', 0, 4, 40) + pad('G', 4, 4, 40) + [(0, 'horns', 50, 3.8, 44), (4, 'horns', 55, 3.8, 44)])
# 4 the fastest runner: the same tune twice as fast
run = lambda t0, v: [(t0 + i / 2, 'spicc', [62, 69, 66, 69][i % 4], .2, v - 14) for i in range(8)] + [(t0 + i, 'contrabass', [38, 45][i % 2], .4, v) for i in range(4)] + [(t0 + i + .5, 'brush', 38, .2, 56) for i in range(4)]
sec('L07-0.1', 'L09-0.3', 14, run(0, 84) + run(4, 84) + run(8, 86) + tune(['xylo', 'pizz'], 78, 0, .5) + tune(['xylo', 'pizz'], 84, 5, .5, 2) + [(10 + i / 2, 'flute', 78 + [0, 1, 3, 5, 7][i], .4, 70) for i in range(5)] + [(12, 'spicc', m, .3, 92) for m in (57, 61, 64, 69)] + [(13, 'spicc', m, .3, 96) for m in (57, 61, 67, 69)], (110, 200))
sec('L09-0.3', 'L09.e+0.42', 4, [(i, 'taiko', 48, .5, 96 if i % 2 == 0 else 84) for i in range(4)] + [(i / 2, 'spicc', [62, 65, 67, 68][i // 2] + 12 * (i % 2), .2, 92) for i in range(8)] + [(0, 'horns', 50, 1.8, 84), (2, 'horns', 53, 1.8, 90), (0, 'contrabass', 38, .5, 96), (2, 'contrabass', 41, .5, 96)], (60, 230))
# 5 (cape in the snow: no music) eleven minutes, and one who will not move
hit('L10-0.04', [('spicc', m, .3, 96) for m in (50, 57, 62, 66, 74)] + [('horns', 62, .4, 80), ('horns', 57, .4, 74), ('timp', 38, None, 88), ('glock', 86, .8, 60)])
sec('L11-0.1', 'L13.w3-0.12', 8, [(i, 'contrabass', [38, 37, 36, 35, 34, 33, 33, 37][i], .5, 84) for i in range(6)] + [(i + .5, 'pizz', [50, 49, 48, 47, 46, 45, 45, 49][i], .2, 54) for i in range(6)] + [(1.5, 'bassoon', 45, .4, 72), (3.5, 'bassoon', 43, .4, 72), (6, 'timp', 38, .6, 84), (6, 'contrabass', 38, .8, 96)], (90, 230))
sec('L13.w3-0.12', 'L15-0.1', 10, oom(['D', 'A7', 'D', 'G', 'A7'], 76) + tune(['pizz', 'marimba'], 76, 0, 1) + tune(['glock'], 46, 0, 1, 12), (90, 210))
# 6 waiting: the tune gets slower and thinner, and stops one note too early when the sun is gone
W = [0, .9, 1.8, 2.4, 3.0, 4.1, 5.3, 6.6]; sec('L15-0.1', 'L16-0.35', 8, [(W[i], 'piano', TUNE[i], 1.4, 64 - 3 * i) for i in range(8)] + pad('D', 0, 3, 40) + pad('Gm', 3, 5, 36), (70, 200)); hit('L15.e+0.02', [('piano', 73, 1.6, 40)])
# 7 one lamp
sec('L16-0.12', 'L17-0.12', 4, [(0, 'contrabass', 38, 4, 56), (0, 'trem', 62, 4, 34), (0, 'trem', 65, 4, 30), (2, 'trem', 68, 2, 32)], (40, 160)); hit('L16.w1-0.05', [('celesta', 81, 1.6, 66)]); hit('L16.w5', [('celesta', 73, 1.8, 58), ('piano', 38, 2.0, 62)])
# 8 storm
mn = [62, 65, 69, 65, 62, 65, 70, 65]; sec('L17-0.12', 'L18-0.2', 10, [(i / 2, 'spicc', mn[i % 8] + (2 if i >= 12 else 0), .2, 88 if i % 4 == 0 else 68) for i in range(20)] + [(i, 'contrabass', [38, 38, 41, 38, 34, 34, 36, 36, 37, 37][i], .4, 92) for i in range(10)] + [(i, 'taiko', 48, .5, 92) for i in (0, 2, 4, 6, 7, 8, 8.5, 9, 9.5)] + pad('Dm', 0, 4, 54, 'trem') + pad('Bb', 4, 4, 60, 'trem') + pad('A', 8, 2, 66, 'trem') + [(4, 'horns', 58, 1.8, 82), (6, 'horns', 60, 1.8, 84), (8, 'horns', 61, 1.9, 90)], (120, 210))
sec('L18-0.2', 'L19.w9+0.1', 12, [(i, 'trem', 62 + i, 1.05, 56 + 3 * i) for i in range(12)] + [(i, 'trem', 57 + i // 2, 1.05, 50 + 3 * i) for i in range(12)] + [(0, 'contrabass', 38, 6, 84), (6, 'contrabass', 37, 6, 92)] + [(i / 2, 'timp', 38, .5, 44 + 2.4 * i) for i in range(12, 24)] + [(8, 'horns', 49, 4, 80), (8, 'horns', 55, 4, 80)], (90, 230))
# 9 (behind the mountain: nothing at all) then she understands: the bell tune, wide and slow
sec('L20.w2-0.1', 'L21-0.1', 8, [(RH[i] * 1.0, x, TUNE[i] - (12 if x == 'horns' else 0), 1.0, v) for i in range(8) for x, v in (('horns', 74), ('strings', 66))] + pad('D', 0, 2, 60) + pad('G', 2, 2, 62) + pad('Bm', 4, 2, 64) + pad('Em', 6, 2, 58) + [(0, 'contrabass', 38, 2, 78), (2, 'contrabass', 43, 2, 78), (4, 'contrabass', 35, 2, 80), (6, 'contrabass', 40, 2, 70), (0, 'harp', 62, 1, 66), (.25, 'harp', 66, 1, 62), (.5, 'harp', 69, 1, 62), (.75, 'harp', 74, 1, 66)], (80, 180))
# 10 a step, and a wait
sec('L21-0.1', 'L21.w3+0.05', 2, [(i / 2, 'spicc', [62, 69, 66, 69][i % 4], .2, 80) for i in range(4)] + [(i / 2, 'xylo', TUNE[i], .2, 72) for i in range(4)], (90, 260))
hit('L21.w9', [('contrabass', 38, .8, 92), ('horns', 50, .9, 62), ('horns', 57, .9, 58)]); hit('L21.w13', [('celesta', 81, 1.2, 60), ('pizz', 62, .3, 62)])
# 11 the quiet: her counting plays the bells again, and the tenth does not come
sec('L22-0.1', 'L25-0.4', 10, [(0, 'strings', 74, 10, 34), (0, 'strings', 69, 10, 32), (6, 'strings', 67, 4, 36), (7.5, 'strings', 73, 2.5, 38), (7.5, 'contrabass', 33, 2.5, 50)], (40, 150), fade_in=.3)
for w, m in (('L23', 71), ('L23.w1', 73), ('L23.w5', 69), ('L23.w6', 74)): hit(w, [('celesta', m + (12 if m > 69 else 12), 1.4, 72), ('piano', m, 1.4, 50)])
# 12 ten
hit('L25+0.02', [('piano', 74, 2.4, 74), ('piano', 62, 2.4, 60), ('celesta', 86, 1.8, 76)])
sec('L25.e+0.4', 'L26-0.35', 2, pad('D', 0, 2, 58) + [(0, 'contrabass', 38, 2, 66)] + [(i * .25, 'harp', m, 1.6, 74) for i, m in enumerate((50, 57, 62, 66, 69, 74))], (40, 160), fade_in=.05)
# 13 home, and this time the tune is whole: ten notes
sec('L26-0.35', 'L28-0.15', 10, [(RH[i], x, TUNE[i] + u, 1.0, v) for i in range(9) for x, u, v in (('strings', 0, 80), ('piano', 0, 76), ('glock', 12, 54), ('horns', -12, 60))] + [(8, 'strings', 74, 2, 86), (8, 'piano', 74, 2, 84), (8, 'glock', 86, 2, 66), (8, 'horns', 62, 2, 72), (8, 'timp', 38, 1, 76)] + sum([pad(c, t, d, 60) + [(t, 'contrabass', CH[c][0] - (12 if CH[c][0] > 47 else 0), d, 82)] for c, t, d in (('D', 0, 2), ('G', 2, 2), ('Bm', 4, 2), ('A7', 6, 2), ('D', 8, 2))], []) + [(i / 2, 'harp', [50, 57, 62, 66][i % 4], .8, 58) for i in range(16)], (80, 170), gain=-4)
# 14 the joke: tiptoe, then shhh
sec('L28-0.15', 'L29-0.35', 8, [(i, 'contrabass', [38, 45, 37, 45, 36, 43, 33, 33][i], .4, 78) for i in range(7)] + [(i + .5, 'pizz', m, .2, 54) for i in range(7) for m in (62, 66 if i < 4 else 67)] + [(1.5, 'bassoon', 54, .3, 68), (2, 'bassoon', 53, .3, 66), (2.5, 'bassoon', 54, .6, 72), (5, 'bassoon', 50, .3, 68), (5.5, 'bassoon', 49, .3, 66), (6, 'bassoon', 45, .8, 74)], (100, 220))
# 15 music box: nine bells ... and the tenth on her smile
sec('L30-0.12', 'L30.e+0.5', 6, [(i, x, TUNE[3 + i] + u, .95, v) for i in range(6) for x, u, v in (('celesta', 12, 74), ('harp', 0, 58))] + [(0, 'strings', 62, 3, 40), (0, 'strings', 57, 3, 38), (3, 'strings', 59, 1, 38), (4, 'strings', 61, 2, 42), (4, 'strings', 57, 2, 40), (0, 'contrabass', 38, 3, 58), (4, 'contrabass', 33, 2, 62)], (70, 160), cut=False)
hit('L30.e+0.5', [('celesta', 86, 1.6, 88), ('piano', 62, 1.6, 66), ('piano', 50, 1.6, 66), ('strings', 62, 1.4, 44), ('strings', 66, 1.4, 42), ('strings', 69, 1.4, 42)])
WIND = [[0, -80], ['L04.w4-0.14', -80], ['L04.w4+0.12', -27], ['L04.w7-0.14', -27], ['L04.w7-0.10', -80], ['L15.w9-0.1', -80], ['L15.e+0.3', -36], ['L16-0.12', -31], ['L16.w5-0.12', -31], ['L16.w5+0.1', -29], ['L17-0.12', -28], ['L17-0.02', -25], ['L18-0.2', -25], ['L18.e', -23], ['L19-0.15', -25], ['L19.w9+0.02', -23], ['L19.w9+0.14', -80],
        ['L20.w7-0.08', -80], ['L20.w7-0.05', -25], ['L20.w11-0.13', -25], ['L20.w11-0.10', -80], ['end', -80]]
FAR = [[0, -80], ['L19.w9+0.7', -80], ['L20-0.2', -44], ['L20.w2-0.1', -40], ['L20.w7-0.08', -36], ['L20.w7-0.05', -80], ['L20.w11-0.12', -80], ['L20.w11', -42], ['L21-0.1', -42], ['L22-0.1', -42], ['L23-0.1', -47], ['L25-0.4', -50], ['L25.e+0.38', -50], ['L25.e+0.4', -80], ['L26-0.37', -80], ['L26-0.33', -46], ['L28-0.15', -42], ['L28', -38], ['L30-0.12', -40], ['L30.e+1.1', -46], ['end', -46]]
S = dict(music=dict(sections=SEC, stops=[], stabs=STAB), curves=[dict(name='storm', curve=WIND), dict(name='storm_far', curve=FAR)], foley=[],
         silences=[dict([('from', 'L19.w9+0.14'), ('to', 'L19.e+0.6'), ('amb', -14), ('why', 'the mountain takes the wind away')])], replay=[dict(line='L02', w=[2, 2], at='L25.e+0.4+0.10', gain=-2, pan=-.1)], oncam=[dict(line='L03', w=[0, 4], who='etta')], loop=True)
json.dump(S, open(R + '/sound/sheets/nine.json', 'w')); [print(*q) for q in LOG]; print('warnings', ep.warn)
