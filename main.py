import os, json, urllib.request as U
PM = [0,8,8,3,5,8,10,5,10,14,16,12,14,20,22,15,20,26,28,22,30,36,38,32,46,50,50,47,0,0,0,0]
def stp(i, dr, dc):
  r = i // 4 + dr; c = 2 * (i % 4) + (i // 4) % 2 + dc
  return 4 * r + c // 2 if 0 <= r < 8 and 0 <= c < 8 else -1
def bits(x):
  while x:
    b = x & -x; yield b.bit_length() - 1; x ^= b
def capf(bm, bk, wm, wk, s, i, king, occ, ene):
  out = []
  def dfs(pos, occ2, ene2, cap, path):
    n0 = len(out)
    for dr in ((s,) if not king else (1, -1)):
      for dc in (1, -1):
        mid = stp(pos, dr, dc)
        land = stp(mid, dr, dc) if mid >= 0 else -1
        if land < 0: continue
        mb = 1 << mid
        if ene2 & mb and not (occ2 >> land) & 1:
          if not king and land // 4 == (7 if s > 0 else 0): out.append((path[0], land, cap | mb, path + (land,)))
          else: dfs(land, occ2 & ~mb, ene2 & ~mb, cap | mb, path + (land,))
    if len(out) == n0 and cap: out.append((path[0], pos, cap, path))
  dfs(i, occ, ene, 0, (i,))
  return out
def gen(bm, bk, wm, wk, s):
  men, kings, ene = (bm, bk, wm | wk) if s > 0 else (wm, wk, bm | bk)
  occ = bm | bk | wm | wk; cp = []
  for msk, kg in ((men,0), (kings,1)):
    for i in bits(msk): cp += capf(bm, bk, wm, wk, s, i, kg, occ, ene)
  if cp: return cp, 1
  mv = []
  for msk, kg in ((men,0), (kings,1)):
    for i in bits(msk):
      for dr in ((s,) if not kg else (1,-1)):
        for dc in (1,-1):
          a = stp(i, dr, dc)
          if a >= 0 and not (occ >> a) & 1: mv.append((i, a, 0, (i, a)))
  return mv, 0
def apm(bm, bk, wm, wk, s, mv):
  f, e, cap, _ = mv; fb = 1 << f; eb = 1 << e
  if s > 0:
    if bm & fb: bm ^= fb | (eb if e // 4 < 7 else 0); bk |= eb if e // 4 == 7 else 0
    else: bk ^= fb; bk |= eb
    return bm, bk, wm & ~cap, wk & ~cap
  if wm & fb: wm ^= fb | (eb if e // 4 > 0 else 0); wk |= eb if e // 4 == 0 else 0
  else: wk ^= fb; wk |= eb
  return bm & ~cap, bk & ~cap, wm, wk
def ev(bm, bk, wm, wk, s):
  return (290 * (bk.bit_count() - wk.bit_count()) + sum(100 + PM[i] for i in bits(bm)) - sum(100 + PM[31 - i] for i in bits(wm))) * s
class E(Exception): pass
nodes = lim = 0; tt = {}
def ab(bm, bk, wm, wk, s, d, a, B, p):
  global nodes; nodes += 1
  if nodes > lim: raise E
  ms, c = gen(bm, bk, wm, wk, s)
  if not ms: return p - 9000
  if (d <= 0 and not c) or p > 60: return ev(bm, bk, wm, wk, s)
  k = (bm,bk,wm,wk,s); t = tt.get(k); h = None
  if t:
    if p and t[0] >= d and (t[1] == 0 or (t[1] == 1 and t[2] >= B) or (t[1] == 2 and t[2] <= a)): return t[2]
    h = t[3]
  if len(ms) > 1:
    ms.sort(key=lambda m: ((m[0],m[1]) != h, -m[2].bit_count() if c else 0))
  a0 = a; best = -99999; bm_ = None
  for mvv in ms:
    nb = apm(bm, bk, wm, wk, s, mvv)
    v = -ab(nb[0], nb[1], nb[2], nb[3], -s, d - 1, -B, -a, p + 1)
    pa = (mvv[0], mvv[1])
    if v > best: best = v; bm_ = pa
    if v > a: a = v
    if a >= B: break
  tt[k] = (d,1 if best >= B else 2 if best <= a0 else 0,best,bm_)
  return best
def choose(r):
  global nodes, lim, tt
  L = r['legal_moves']
  if len(L) == 1: return L[0]
  ps = r['position'].split(); mm = [0,0,0,0]
  for i, ch in enumerate(ps[0]):
    j = 'bBwW'.find(ch)
    if j >= 0: mm[j] |= 1 << i
  bm, bk, wm, wk = mm
  s = 1 if ps[1] == 'b' else -1
  n = (bm | bk | wm | wk).bit_count()
  lim = (28000,18000,12000,8500,6000)[(n>5)+(n>8)+(n>12)+(n>18)]
  nodes = 0; tt = {}
  ms, _ = gen(bm, bk, wm, wk, s); bestpath = ms[0][3]; k = (bm,bk,wm,wk,s)
  bp = {(m[0], m[1]): m[3] for m in ms}
  for d in range(1, 40):
    try:
      ab(bm, bk, wm, wk, s, d, -99999, 99999, 0)
      bestpath = bp.get(tt[k][3], bestpath)
    except E: break
  mv = ''.join("abcdefgh"[2 * (i % 4) + i // 4 % 2] + str(i // 4 + 1) for i in bestpath)
  return mv if mv in L else L[0]
u = os.environ['MAKEFUN_ENV_URL']
def post(path, d):
  return json.load(U.urlopen(U.Request(u + path, json.dumps(d).encode(), {'Content-Type':'application/json'})))
while 1:
  r = post('/game', {})
  if r.get('status') == 'done': break
  g = r['game']
  while r.get('legal_moves'): r = post('/move', {'game': g, 'move': choose(r)})
