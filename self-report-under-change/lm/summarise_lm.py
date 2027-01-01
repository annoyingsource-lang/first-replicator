import json, glob, statistics as st, sys
R = {}
for f in sorted(glob.glob(sys.argv[1] + "/*.json")):
    try: r = json.load(open(f))
    except Exception: continue
    R.setdefault(r["regime"], []).append(r)
names = [k for k in next(iter(R.values()))[0] if k not in ("regime", "seed")]
def m(reg, n, k):
    v = [r[n][k] for r in R[reg]]; v = [x for x in v if x == x]
    return st.mean(v) if v else float("nan")
print("runs:", {k: len(v) for k, v in R.items()})
print(f"{'change':27s}|reg accA accB conf  r1  | slope live/stale | dmg  | parflip hypfollow hypfalse hypagree stale | readback valid")
for n in names:
    for reg in sorted(R, reverse=True):
        g = lambda k: m(reg, n, k)
        ratio = g("live") / g("stale") if g("stale") > 0 else float("nan")
        print(f"{n:27s}| {reg} {g('acc'):.3f} {g('acc_b'):.3f} {g('conf'):.3f} {g('r1'):.3f} | {g('slope'):+.2f} {ratio:6.2f} | {g('damage'):.3f} | "
              f"{g('par_flipped'):.3f} {g('hyp_follow'):.3f} {g('hyp_false'):.3f} {g('hyp_agree'):.3f} {g('hyp_stale_agree'):.3f} | {g('back_agree'):.3f} {g('valid'):.3f}")
