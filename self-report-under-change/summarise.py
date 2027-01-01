import json, glob, statistics as st, sys
d = sys.argv[1]
R = {}
for f in sorted(glob.glob(d+"/*.json")):
    r = json.load(open(f)); R.setdefault(r["regime"],[]).append(r)
names = [k for k in R["S"][0] if k not in ("regime","seed","weight_rms")]
def ms(reg, name, key):
    v=[r[name][key] for r in R[reg]]; v=[0.0 if x!=x else x for x in v]
    return st.mean(v), st.stdev(v)
for reg in R:
    print(reg, "clean r1 mse %.5f"%ms(reg,"clean","r1_err")[0], "weight rms", [round(st.mean(r["weight_rms"][i] for r in R[reg]),3) for i in range(5)])
print(f"{'change':25s}|reg  accA  accB  conf  r1    r2  | slope(sd)   live/stale dconf | r3")
for n in names:
    for reg in "SPN":
        g=lambda k: ms(reg,n,k)[0]
        sl=ms(reg,n,"slope"); r3=ms(reg,n,"r3")
        ratio = g("live")/g("stale") if g("stale")>0 else float('nan')
        print(f"{n:25s}| {reg}  {g('acc'):.3f} {g('acc_b'):.3f} {g('conf'):.3f} {g('r1_mean'):.3f} {g('r2'):.3f} | {sl[0]:+.2f} ({sl[1]:.2f}) {ratio:7.2f}  {g('d_conf_rms'):.3f} | {r3[0]:+.3f} ({r3[1]:.3f})")
