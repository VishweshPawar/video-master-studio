"""Score of "Forty Jars" -> studio/sound/sheets/jars.json
The idea: Posy's tune is three notes (up, up, down: D, F sharp, E) and it always stops one step above home. Nobody plays the missing fourth note, home,
until her window turns gold ("gold") and then once more on the very last word ("home"). Where she might not wake up, there is no music at all.
Run again after every change of voice or shots: section lengths follow the real voice."""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio'); sys.path.insert(0, R + '/sound')
from timeline import Episode
ep = Episode(R + '/episodes/jars'); SEC, STAB, LOG = [], [], []
CH = dict(D=[50, 54, 57], Dm=[50, 53, 57], A=[45, 49, 52], A7=[45, 49, 55], G=[43, 47, 50], Bm=[47, 50, 54], Gm=[43, 46, 50], Bb=[46, 50, 53], Em=[40, 43, 47], Fsm=[42, 45, 49])
UP3 = [74, 78, 76]; UPm = [74, 77, 76]                                       # the tune; the second one has the sad middle note
def sec(a, z, beats, notes, bpm=(50, 190), **k):
    d = ep.at(z) - ep.at(a); b = 60 * beats / d; LOG.append((a, z, round(d, 2), beats, round(b))); assert beats % 2 == 0
    if not bpm[0] <= b <= bpm[1]: print('TEMPO?', a, z, round(b))
    SEC.append(dict(style='score', **{'from': a, 'to': z}, bpm=round(b, 4), notes=[list(n) for n in notes if n[0] < beats], **k))
def hit(at, notes, gain=0): STAB.append(dict(at=at, kind='one_low', notes=[list(n) for n in notes], gain=gain))
def three(ins, vel, t0=0, step=1.0, up=0, n=(74, 78, 76), last=1.8): return [(t0 + i * step, x, m + up, (last if i == 2 else .9) * step, vel) for i, m in enumerate(n) for x in ins]
def pad(ch, t, d, vel, ins='strings', up=12): return [(t, ins, m + up, d, vel) for m in CH[ch]]
def oom(chs, vel=78, t0=0, per=2, bass='contrabass'):
    o = []
    for i, c in enumerate(chs):
        t = t0 + i * per; o += [(t, bass, CH[c][0] - (12 if CH[c][0] > 47 else 0), .7, vel + 8)] + [(t + 1, 'pizz', m + 12, .3, vel - 18) for m in CH[c]]
    return o
def run8(t0, beats, ns, vel, bass, ins='spicc'): return [(t0 + i / 2, ins, ns[i % len(ns)], .2, vel if i % 4 == 0 else vel - 18) for i in range(beats * 2)] + [(t0 + i, 'contrabass', bass[i % len(bass)], .4, vel + 6) for i in range(beats)]
# 1 the flying town: bright, quick, and the tune right away in the first second
sec(0, 'L02-0.06', 6, oom(['D', 'G', 'A7'], 82) + three(['marimba', 'pizz'], 84, 0, .5) + three(['glock'], 52, 0, .5, 12) + three(['marimba', 'pizz'], 84, 2, .5, 5) + [(4 + i / 4, 'harp', m, .6, 70 + 3 * i) for i, m in enumerate((57, 61, 64, 67, 69, 73, 76, 79))])
# 2 the rule: the floor drops out under "last bell", and the Collectors get their two low notes
sec('L02-0.06', 'L02.w5-0.02', 2, [(0, 'contrabass', 38, 2, 88), (0, 'strings', 62, 2, 52), (0, 'strings', 65, 2, 50), (1, 'trem', 73, 1, 50)], (50, 260))
sec('L02.w5+0.55', 'L03-0.14', 4, [(i, 'contrabass', [38, 39, 38, 37][i], .5, 96) for i in range(4)] + [(i, 'taiko', 48, .5, 84) for i in (0, 2)] + [(0, 'horns', 50, 1.8, 82), (2, 'horns', 51, 1.8, 86), (0, 'trem', 62, 2, 62), (0, 'trem', 65, 2, 58), (2, 'trem', 63, 2, 64), (2, 'trem', 66, 2, 60)], (60, 230))
# 3 the secret
sec('L03-0.14', 'L04-0.12', 4, [(0, 'trem', 62, 4, 34), (0, 'trem', 69, 4, 30), (0, 'contrabass', 38, 3.6, 56), (1.5, 'harp', 74, 1, 52), (2, 'harp', 78, 1, 54), (2.5, 'harp', 81, 1.5, 56)], (60, 230))
# 4 good morning, Dax
sec('L04-0.12', 'L06-0.12', 12, oom(['D', 'G', 'A7', 'D', 'G', 'A7'], 78) + [(t, 'marimba', m, .5, 78) for t, m in ((0, 74), (.5, 78), (1, 76), (2, 71), (2.5, 74), (3, 79), (4, 73), (4.5, 76), (5, 74), (6, 74), (6.5, 78), (7, 76), (8, 79), (8.5, 78), (9, 76), (10, 73), (10.5, 71), (11, 69))] + [(6, 'clarinet', 74, 1.8, 60), (8, 'clarinet', 71, 1.8, 58), (10, 'clarinet', 73, 1.6, 60)] + [(i + .5, 'brush', 38, .2, 52) for i in range(12)], (90, 190))
# 5 three days, three little pictures: heavy, light, wrong
sec('L06-0.12', 'L07-0.12', 4, [(0, 'timp', 38, .6, 92), (0, 'contrabass', 38, .7, 100), (1, 'taiko', 48, .5, 82), (2, 'timp', 45, .6, 90), (2, 'contrabass', 33, .7, 98), (3, 'taiko', 48, .5, 86), (0, 'horns', 50, .8, 86), (1, 'horns', 54, .8, 84), (2, 'horns', 57, 1.6, 92), (0, 'bassoon', 38, .8, 84), (2, 'bassoon', 45, 1.4, 84)], (80, 230))
sec('L07-0.12', 'L08-0.12', 6, [(0, 'contrabass', 43, .5, 86), (1, 'contrabass', 43, .5, 80), (0, 'pizz', 59, .3, 72), (1, 'pizz', 62, .3, 74)] + [(2 + i / 4, 'spicc', m, .2, 74 + 3 * i) for i, m in enumerate((62, 64, 66, 67, 69, 71, 73, 74))] + [(2 + i / 4, 'flute', m + 12, .24, 60 + 2 * i) for i, m in enumerate((62, 64, 66, 67, 69, 71, 73, 74))] + [(4, 'glock', 90, 1, 58), (4, 'harp', 78, 1.6, 74), (4, 'harp', 74, 1.6, 74), (4, 'strings', 74, 2, 60), (4, 'strings', 66, 2, 54)], (90, 230))
sec('L08-0.12', 'L08.w5-0.05', 4, [(t + .05 * i, 'uke', m, .5, 82) for t in (0, 1.5, 2.5) for i, m in enumerate((55, 59, 62, 67))] + three(['clarinet'], 70, 0, 1) + [(0, 'contrabass', 43, .8, 80), (2, 'contrabass', 45, .8, 80)], (80, 230))
sec('L08.w5-0.05', 'L09-0.15', 4, [(0, 'bassoon', 50, .4, 78), (.5, 'bassoon', 49, .4, 74), (1, 'bassoon', 48, .9, 80), (0, 'contrabass', 38, .5, 82), (1, 'contrabass', 36, .5, 80), (2.5, 'bassoon', 41, 1.3, 88), (2.5, 'contrabass', 41, .8, 90)], (80, 230))
# 6 the Quiet: a music box that forgets how it goes on
sec('L09-0.15', 'L11-0.12', 8, [(t, 'celesta', m, 1.6, v) for t, m, v in ((0, 74, 70), (.75, 77, 66), (1.5, 76, 68), (4, 74, 60), (4.9, 77, 54), (6.8, 74, 44))] + pad('Dm', 0, 4, 40) + pad('Bb', 4, 4, 42) + [(0, 'contrabass', 38, 4, 60), (4, 'contrabass', 34, 4, 62)], (60, 130))
sec('L11-0.12', 'L12-0.04', 4, [(t, 'piano', m, 1.4, v) for t, m, v in ((0, 74, 58), (.8, 77, 60), (1.6, 76, 62), (3, 69, 50))] + pad('Gm', 0, 2, 44) + pad('A', 2, 2, 44) + [(0, 'contrabass', 43, 2, 60), (2, 'contrabass', 33, 2, 62)], (60, 190))
hit('L12-0.02', [('timp', 38, None, 88), ('contrabass', 26 + 12, 1.4, 96), ('horns', 50, 1.4, 66), ('horns', 53, 1.4, 62), ('trem', 74, 1.5, 48), ('trem', 77, 1.5, 44)])
# 7 one jar left
sec('L13-0.12', 'L14-0.06', 8, [(i, 'contrabass', [38, 45, 43, 45, 38, 45, 42, 40][i], .4, 76) for i in range(8)] + [(i + .5, 'pizz', m, .25, 56) for i in range(8) for m in ((62, 66) if i % 4 < 2 else (59, 67))] + [(0, 'clarinet', 69, .9, 60), (1, 'clarinet', 71, .4, 60), (1.5, 'clarinet', 73, .4, 60), (2, 'clarinet', 74, 1.8, 64), (5, 'clarinet', 73, .4, 58), (5.5, 'clarinet', 71, .4, 58), (6, 'clarinet', 69, 1.6, 60)], (90, 230))
sec('L14-0.06', 'L15-0.1', 6, pad('D', 0, 3, 50) + pad('G', 3, 3, 50) + [(0, 'contrabass', 38, 3, 64), (3, 'contrabass', 43, 3, 62), (0, 'strings', 81, 6, 38)] + [(i / 2, 'harp', m, 1.2, 60) for i, m in enumerate((50, 57, 62, 66, 69, 74, 55, 62, 67, 71, 74, 79))], (70, 150))
sec('L15-0.1', 'L16-0.1', 4, [(0, 'contrabass', 38, 4, 48), (0, 'strings', 62, 4, 34), (0, 'strings', 69, 4, 32)], (50, 150))
# 8 he nearly has it
sec('L16-0.1', 'L17-0.1', 6, [(0, 'clarinet', 74, .9, 64), (1, 'clarinet', 78, .9, 64), (2, 'clarinet', 76, 1.4, 66), (0, 'contrabass', 38, .5, 72), (1, 'pizz', 62, .3, 58), (1, 'pizz', 66, .3, 58), (2, 'contrabass', 45, .5, 72), (4, 'bassoon', 52, .4, 66), (4.5, 'bassoon', 51, .4, 62), (5, 'bassoon', 50, .8, 68), (4, 'contrabass', 40, .4, 70), (5, 'contrabass', 33, .5, 74)], (80, 190))
# 9 the jar takes him for a walk
sec('L17-0.1', 'L18-0.12', 14, run8(0, 14, [62, 69, 66, 69], 82, [38, 45, 38, 45, 43, 38, 45, 40]) + three(['xylo', 'pizz'], 80, 0, .5) + three(['xylo', 'pizz'], 80, 2, .5, 5) + three(['xylo', 'pizz'], 82, 5, .5) + three(['xylo', 'pizz'], 84, 8, .5, 7) + [(10, 'flute', 74, .9, 74), (11, 'flute', 78, .9, 74), (12, 'flute', 76, 1.8, 76), (10, 'strings', 62, 4, 58), (10, 'strings', 69, 4, 56)] + [(i + .5, 'brush', 38, .2, 56) for i in range(14)], (110, 190))
# 10 the bell: everything lets go for one beat, then a slow walk to the shelf
sec('L18.w5-0.05', 'L19-0.1', 4, pad('Bm', 0, 2, 58) + pad('G', 2, 2, 58) + [(0, 'contrabass', 35, 2, 78), (2, 'contrabass', 43, 2, 78)] + [(i, 'timp', 38, .5, 58) for i in range(4)] + [(0, 'horns', 59, 1.8, 56), (2, 'horns', 62, 1.8, 58)], (60, 150))
sec('L19-0.1', 'L20-0.06', 2, [(0, 'trem', 62, 2, 48), (0, 'trem', 68, 2, 46), (0, 'contrabass', 38, 2, 72), (1, 'trem', 71, 1, 48)], (50, 150))
sec('L20.e+0.02', 'L21.w9-0.08', 4, [(0, 'contrabass', 38, .4, 72)] + [(i / 2, 'pizz', 62 + i, .2, 52 + 4 * i) for i in range(8)] + [(i / 2 + .25, 'xylo', 74 + i, .15, 50 + 3 * i) for i in range(8)], (60, 190))
# 11 the hunt
mn = [62, 65, 69, 65, 62, 68, 71, 68]
sec('L21.w9-0.04', 'L22.w8-0.06', 8, run8(0, 8, mn, 92, [38, 38, 41, 38, 38, 38, 44, 45]) + [(i, 'taiko', 48, .5, 92 if i % 2 == 0 else 76) for i in range(8)] + [(2, 'horns', 50, 1.8, 82), (4, 'horns', 53, 1.8, 84), (6, 'horns', 56, 1.8, 88)] + [(4, 'trem', 74, 2, 54), (6, 'trem', 77, 2, 58)], (110, 190))
sec('L22.w8-0.06', 'L22.w14-0.06', 4, run8(0, 4, mn, 94, [38, 38, 34, 33]) + [(i, 'taiko', 48, .5, 94) for i in range(4)] + [(2.6, 'horns', 49, 1.2, 98), (2.6, 'horns', 55, 1.2, 96), (2.6, 'timp', 37, .8, 96)], (100, 230))
sec('L22.w14-0.06', 'L23-0.06', 4, run8(0, 3, [65, 68, 71, 74], 94, [41, 44, 47]) + [(i, 'taiko', 48, .5, 96) for i in (0, 1, 2)] + [(2.8, 'horns', 50, 1.0, 100), (2.8, 'horns', 56, 1.0, 98), (2.8, 'horns', 62, 1.0, 96), (2.8, 'timp', 38, 1.0, 100), (2.8, 'contrabass', 38, 1.0, 100)], (100, 230))
hit('L23+0.02', [('bassoon', 43, .35, 78)]); hit('L23.w2', [('bassoon', 42, .5, 78)]); hit('L23.w5', [('celesta', 86, 1.0, 72)])      # and I had ... a night light
# 12 a polite question from lamp to lamp ... and nothing
sec('L24-0.1', 'L24.w13-0.12', 8, [(0, 'contrabass', 38, 4, 58), (4, 'contrabass', 43, 2, 62), (6, 'contrabass', 45, 2, 66)] + pad('D', 0, 4, 42) + pad('G', 4, 2, 48) + pad('A', 6, 2, 54) + [(i / 2, 'harp', m, 1, 62 + i) for i, m in enumerate((62, 66, 69, 74, 66, 69, 74, 78, 67, 71, 74, 79, 69, 73, 76, 81))] + [(6 + i / 4, 'trem', 81, .3, 44 + 4 * i) for i in range(8)], (90, 190))
hit('L25.e+0.03', [('bassoon', 45, .3, 80), ('pizz', 57, .2, 70)]); 
# 13 home
sec('L26-0.1', 'L27-0.12', 8, run8(0, 6, [62, 69, 66, 69], 78, [38, 45, 43, 45, 47, 45]) + three(['clarinet', 'pizz'], 74, 0, 1) + [(4 + i / 4, 'harp', m, .8, 66 + 2 * i) for i, m in enumerate((62, 66, 69, 74, 78, 81, 86, 90))] + pad('G', 6, 2, 46) + [(6, 'contrabass', 43, 2, 58)], (90, 190))
sec('L27-0.12', 'L28-0.1', 4, [(0, 'contrabass', 38, 4, 46), (0, 'strings', 62, 4, 34), (0, 'strings', 69, 4, 32)], (50, 150))
sec('L28-0.1', 'L28.w4-0.06', 2, [(0, 'strings', 67, 2, 50), (0, 'strings', 71, 2, 48), (1, 'strings', 73, 1, 54), (0, 'contrabass', 45, 2, 60)] + [(1 + i / 4, 'harp', m, .6, 60 + 3 * i) for i, m in enumerate((69, 73, 76, 79))], (60, 190))
# 14 the bathroom: her tune, warm and whole, and still without its last note
sec('L28.w4-0.06', 'L29-0.12', 6, [(t + .05 * i, 'uke', m, .8, 74) for t, c in ((0, (50, 57, 62, 66)), (1, (57, 62, 66)), (2, (57, 62, 66)), (3, (55, 59, 62, 67)), (4, (59, 62, 67)), (5, (57, 61, 64, 67))) for i, m in enumerate(c)] + [(0, 'contrabass', 38, 2, 66), (3, 'contrabass', 43, 2, 66), (0, 'strings', 66, 3, 40), (3, 'strings', 67, 3, 40), (0, 'glock', 86, 1, 40), (3, 'glock', 90, 1, 38)], (90, 190))
# 15 the truth
hit('L29-0.02', [('timp', 38, None, 90), ('contrabass', 38, 1.1, 96), ('horns', 50, 1.0, 72), ('strings', 62, 1.2, 60), ('strings', 65, 1.2, 58)]); hit('L29.w2-0.02', [('timp', 38, None, 94), ('contrabass', 34, 1.4, 98), ('horns', 46, 1.4, 78), ('horns', 53, 1.4, 74), ('trem', 74, 1.4, 56), ('trem', 77, 1.4, 52)])
sec('L30-0.12', 'L31-0.35', 6, [(i, 'contrabass', [38, 38, 37, 37, 36, 34][i], .9, 80 + 2 * i) for i in range(6)] + pad('Dm', 0, 2, 56, 'trem') + pad('Gm', 2, 1.4, 60, 'trem') + [(3.4, 'horns', 50, 2.4, 92), (3.4, 'horns', 53, 2.4, 90), (3.4, 'horns', 58, 2.4, 88), (3.4, 'strings', 74, 2.4, 70), (3.4, 'strings', 77, 2.4, 66), (3.4, 'timp', 38, 1, 92), (3.4, 'contrabass', 34, 2.4, 96)], (90, 190))
# 16 the Keeper: a lullaby that is a little too tidy
sec('L31-0.1', 'L32.w3-0.06', 6, [(t, 'celesta', m, .9, 58) for t, m in ((0, 81), (1, 77), (2, 76), (3, 74), (4, 77), (5, 69))] + pad('Dm', 0, 3, 42) + pad('Bb', 3, 3, 44) + [(0, 'contrabass', 38, 3, 62), (3, 'contrabass', 34, 3, 62)], (60, 150))
sec('L32.w3-0.06', 'L32.w10-0.08', 4, oom(['D', 'G'], 80) + [(i / 4, 'harp', m, .5, 74) for i, m in enumerate((62, 66, 69, 74, 78, 81, 86, 81, 67, 71, 74, 79, 83, 86, 91, 86))] + [(0, 'flute', 86, 1.8, 66), (2, 'flute', 83, 1.8, 66), (0, 'horns', 62, 2, 64), (2, 'horns', 59, 2, 64), (0, 'strings', 74, 2, 60), (2, 'strings', 74, 2, 60)], (90, 190))
sec('L32.w10-0.08', 'L33-0.08', 2, pad('Dm', 0, 2, 46) + [(0, 'contrabass', 38, 1.4, 64), (0, 'celesta', 77, .9, 56), (1, 'celesta', 74, .9, 54)], (60, 190))
sec('L33.w4', 'L35-0.12', 2, [(0, 'strings', 62, 2, 38), (0, 'contrabass', 38, 2, 56), (1, 'strings', 63, 1, 36)], (40, 190))
# 17 so I gave it back. Just not to the Keeper
sec('L35-0.12', 'L35.w5-0.06', 2, pad('Bb', 0, 1, 50) + pad('Gm', 1, 1, 50) + [(0, 'contrabass', 34, 1, 72), (1, 'contrabass', 43, 1, 68)], (60, 190))
sec('L35.w5-0.06', 'L36-0.12', 4, pad('G', 0, 2, 60) + pad('A', 2, 2, 66) + [(0, 'contrabass', 43, 2, 80), (2, 'contrabass', 45, 2, 84), (0, 'horns', 55, 1.8, 66), (2, 'horns', 57, 1.8, 72)] + [(i / 2, 'spicc', 62 + [0, 5, 9, 12, 2, 7, 11, 14][i], .3, 66 + 3 * i) for i in range(8)], (90, 230))
sec('L36-0.12', 'L37-0.12', 4, [(0, 'piano', 74, 1, 66), (1, 'piano', 78, 1, 64), (2, 'piano', 76, 2, 62), (0, 'strings', 62, 4, 40), (0, 'strings', 66, 4, 38), (0, 'contrabass', 38, 2, 50)], (90, 190))
# 18 (nothing at all: L37)   ... then: up on "opened", up on "eyes", down on "window", and home on "gold"
sec('L38-0.06', 'L38.w2-0.04', 2, [(0, 'strings', 62, 2, 40), (0, 'strings', 69, 2, 38)], (60, 230), fade_in=.1)
sec('L38.w2-0.04', 'L38.w7-0.04', 4, pad('G', 0, 2, 54) + pad('A', 2, 2, 62) + [(0, 'contrabass', 43, 2, 66), (2, 'contrabass', 45, 2, 74)] + [(2 + i / 4, 'harp', m, .6, 62 + 4 * i) for i, m in enumerate((57, 61, 64, 69, 73, 76, 81, 85))], (90, 230))
for w, m, v in (('L38.w2', 74, 78), ('L38.w4', 78, 82)): hit(w, [('piano', m, 1.4, v), ('celesta', m + 12, 1.4, v - 6), ('strings', m, .9, 62)])
sec('L38.w7-0.04', 'L38.w12-0.04', 4, pad('A7', 0, 4, 72) + [(0, 'contrabass', 45, 2, 88), (2, 'contrabass', 33, 2, 90)] + [(0, x, 76 + u, 3.6, v) for x, u, v in (('strings', 0, 84), ('horns', -12, 74), ('piano', 0, 82), ('glock', 12, 54))] + [(i / 2, 'harp', m, .6, 74) for i, m in enumerate((57, 61, 64, 69, 73, 76, 81, 85))], (90, 230))
hit('L38.w12-0.02', [('strings', 74, 1.1, 90), ('strings', 66, 1.1, 78), ('strings', 69, 1.1, 78), ('horns', 62, 1.1, 84), ('horns', 57, 1.1, 78), ('piano', 74, 1.4, 88), ('piano', 50, 1.4, 84), ('glock', 86, 1.4, 66), ('timp', 38, None, 84), ('contrabass', 38, 1.1, 94), ('harp', 86, 1.4, 80), ('harp', 81, 1.4, 76)])
# 19 the joke on tiptoe
sec('L39.w1-0.02', 'L40-0.1', 6, [(i, 'contrabass', [38, 45, 37, 45, 36, 33][i], .4, 78) for i in range(5)] + [(i + .5, 'pizz', m, .2, 56) for i in range(4) for m in (62, 66)] + [(4, 'bassoon', 50, .3, 74), (4.5, 'bassoon', 49, .3, 70), (5, 'bassoon', 45, .8, 80)], (100, 260))
# 20 the tower
sec('L40-0.1', 'L40.w4-0.05', 2, [(0, 'trem', 81, 2, 40), (0, 'contrabass', 38, 2, 54)], (60, 190))
sec('L40.w4-0.05', 'L41-0.08', 6, [(i, 'trem', 62 + [0, 2, 4, 5, 7, 9][i], 1.05, 54 + 4 * i) for i in range(6)] + [(i, 'trem', 57 + [0, 0, 2, 2, 4, 4][i], 1.05, 50 + 4 * i) for i in range(6)] + [(0, 'contrabass', 45, 6, 76)] + [(3 + i / 2, 'timp', 45, .4, 48 + 5 * i) for i in range(6)], (90, 190))
# 21 thirty-nine songs at once: the same three notes from every side
SONGS = [('marimba', 0, 0), ('flute', .5, 12), ('pizz', 1, 7), ('celesta', 1.5, 12), ('clarinet', 2, 5), ('glock', 2.5, 12), ('xylo', 3, 7), ('harp', 3.5, 0), ('marimba', 4, 5), ('flute', 4.5, 7), ('celesta', 5, 9), ('pizz', 5.5, 0), ('clarinet', 6, 0)]
sec('L41-0.08', 'L42-0.08', 8, sum([three([x], 74 if x != 'glock' else 50, t, .5, u) for x, t, u in SONGS], []) + run8(0, 8, [62, 69, 66, 69], 80, [38, 45, 38, 45, 43, 43, 45, 45]) + pad('D', 0, 4, 60) + pad('G', 4, 2, 62) + pad('A', 6, 2, 66) + [(i, 'taiko', 48, .5, 70 + 2 * i) for i in range(8)], (110, 190))
# 22 up on "every one", up on "them", down on "wanted", home on "home"
sec('L42-0.08', 'L42.w8-0.03', 6, pad('Bm', 0, 2, 74) + pad('G', 2, 2, 76) + pad('A', 4, 2, 82) + [(0, 'contrabass', 35, 2, 90), (2, 'contrabass', 43, 2, 90), (4, 'contrabass', 45, 2, 94)] + [(t, x, m + u, 1.9, v) for t, m in ((0, 74), (2, 78), (4, 76)) for x, u, v in (('strings', 0, 88), ('horns', -12, 80), ('piano', 0, 80), ('glock', 12, 54))] + [(i / 2, 'spicc', [62, 66, 71, 74, 62, 67, 71, 74, 64, 69, 73, 76][i], .25, 78 + i) for i in range(12)] + [(i, 'taiko', 48, .5, 80 + 3 * i) for i in range(6)] + [(4 + i / 4, 'timp', 45, .3, 60 + 4 * i) for i in range(8)], (110, 230))
sec('L42.w8-0.03', 'end', 4, [(0, x, m, 3.4, v) for x, m, v in (('strings', 74, 92), ('strings', 66, 80), ('strings', 69, 80), ('strings', 62, 78), ('horns', 62, 86), ('horns', 57, 80), ('horns', 50, 80), ('piano', 74, 88), ('piano', 50, 86), ('piano', 38, 84), ('glock', 86, 66), ('contrabass', 38, 96))] + [(0, 'timp', 38, 1, 96), (0, 'taiko', 48, .5, 96)] + [(.25 + i / 4, 'harp', m, .8, 74 - 2 * i) for i, m in enumerate((62, 66, 69, 74, 78, 81, 86, 90))] + [(2.5, 'celesta', 74, .6, 62), (3, 'celesta', 78, .6, 60), (3.5, 'celesta', 76, .5, 58)], (60, 150), cut=False)
NIGHT = [[0, -80], ['L03-0.05', -80], ['L03', -38], ['L04-0.1', -38], ['L04-0.05', -80], ['L21.w9-0.1', -80], ['L21.w9', -36], ['L24.w13', -36], ['L24.w14', -44], ['L25', -40], ['L26.w5-0.1', -38], ['L26.w5', -80], ['L38.w6-0.05', -80], ['L38.w6', -40], ['L39-0.1', -40], ['L39-0.05', -80], ['L40.w5-0.05', -80], ['L40.w5', -38], ['L41-0.05', -38], ['L41', -80], ['end', -80]]
S = dict(music=dict(sections=SEC, stops=[], stabs=STAB), curves=[dict(name='nightlane', curve=NIGHT)], foley=[],
         silences=[dict([('from', 'L24.w13+0.05'), ('to', 'L25-0.12'), ('amb', -10), ('why', 'every lamp is out')]), dict([('from', 'L37-0.1'), ('to', 'L38-0.1'), ('amb', -14), ('why', 'nothing happened')])], replay=[],
         oncam=[dict(line='L03', w=[0, 3], who='dax'), dict(line='L04', w=[0, 2], who='dax'), dict(line='L23', w=[0, 5], who='dax')], loop=True)
json.dump(S, open(R + '/sound/sheets/jars.json', 'w')); [print(*q) for q in LOG]; print('warnings', ep.warn)
