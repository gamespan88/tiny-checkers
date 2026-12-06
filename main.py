import os,json,urllib.request as U
PM = [ord(c)-40 for c in "(00+-02-26846<>7<BD>FLNHVZZW(((("]
STP = [[4 * r2 + c2 // 2 if 0 <= r2 < 8 and 0 <= c2 < 8 else -1 for dr, dc in ((1,1),(1,-1),(-1,1),(-1,-1)) for r2, c2 in [(i // 4 + dr, 2 * (i % 4) + (i // 4) % 2 + dc)]] for i in range(32)]
FWD = ((2,3),(0,1))
def bits(x):
  while x:
    yield (x & -x).bit_length() - 1; x &= x - 1
def capf(s, i, king, occ, ene):
  out = []
  def dfs(pos, occ2, ene2, cap, path):
    n0 = len(out)
    for ix in (range(4) if king else FWD[s > 0]):
      mid = STP[pos][ix]
      land = STP[mid][ix] if mid >= 0 else -1
      if land < 0: continue
      mb = 1 << mid
      if ene2 & mb and not (occ2 >> land) & 1:
        if not king and land // 4 == (7 if s > 0 else 0): out.append((path[0], land, cap | mb, path + (land,)))
        else: dfs(land, occ2 & ~mb, ene2 & ~mb, cap | mb, path + (land,))
    if len(out) == n0 and cap: out.append((path[0], pos, cap, path))
  dfs(i, occ, ene, 0, (i,))
  return out
def gen(bm, bk, wm, wk, s):
  men, kings = (bm, bk) if s > 0 else (wm, wk)
  occ = bm | bk | wm | wk; cp = []
  for msk, kg in ((men,0), (kings,1)):
    for i in bits(msk): cp += capf(s, i, kg, occ, wm | wk if s > 0 else bm | bk)
  if cp: return cp, 1
  mv = []
  for msk, kg in ((men,0), (kings,1)):
    for i in bits(msk):
      for ix in (range(4) if kg else FWD[s > 0]):
        a = STP[i][ix]
        if a >= 0 and not (occ >> a) & 1: mv.append((i, a, 0, (i, a)))
  return mv, 0
def apm(bm, bk, wm, wk, s, mv):
  f, e, cap, _ = mv; fb = 1 << f; eb = 1 << e; r = e // 4
  if s > 0:
    if bm & fb: bm ^= fb | (eb if r < 7 else 0); bk |= eb if r == 7 else 0
    else: bk ^= fb | eb
    return bm, bk, wm & ~cap, wk & ~cap
  if wm & fb: wm ^= fb | (eb if r > 0 else 0); wk |= eb if r == 0 else 0
  else: wk ^= fb | eb
  return bm & ~cap, bk & ~cap, wm, wk
def ev(bm, bk, wm, wk, s):
  kb = bk.bit_count() - wk.bit_count(); mb = bm.bit_count() - wm.bit_count()
  t = 290*kb + sum(100+PM[i] for i in bits(bm)) - sum(100+PM[31-i] for i in bits(wm))
  return (t + (mb*100 + kb*290) * (24 - (bm | bk | wm | wk).bit_count()) // 40) * s
class E(Exception): pass
nodes = lim = 0; tt = {}
def ab(bm, bk, wm, wk, s, d, a, B, p):
  global nodes; nodes += 1
  if nodes > lim: raise E
  ms, c = gen(bm, bk, wm, wk, s)
  if not ms: return p - 9000
  if d <= 0 and not c: return ev(bm, bk, wm, wk, s)
  k = (bm,bk,wm,wk,s); t = tt.get(k); h = None
  if t:
    if p and t[0] >= d and (not t[1] or (t[1] == 1 and t[2] >= B) or (t[1] == 2 and t[2] <= a)): return t[2]
    h = t[3]
  if h and len(ms) > 1:
    for ix, m in enumerate(ms):
      if (m[0], m[1]) == h: ms.insert(0, ms.pop(ix)); break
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
  ps = r['position'].split()
  bm, bk, wm, wk = (sum(1 << i for i, ch in enumerate(ps[0]) if ch == c) for c in 'bBwW')
  s = 1 if ps[1] == 'b' else -1
  n = (bm | bk | wm | wk).bit_count()
  lim = (38000,24000,16000,11000,8000)[(n>5)+(n>8)+(n>12)+(n>18)]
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
