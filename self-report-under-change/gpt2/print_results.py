import json, sys
for f in sys.argv[1:]:
    r = json.load(open(f)); print(f, r["regime"], r["seed"])
    print(f"{'change':30s} accA  accRev conf  r1    slope  ratio  dconf  dmg/max | flip  follow false agree stale")
    for n, d in r.items():
        if not isinstance(d, dict): continue
        ratio = d["live"]/d["stale"] if d["stale"] > 0 else float("nan")
        ex = f" | p_low {d['p_low']:.3f} r1n {d['r1_norm']:.3f} slope_n {d['slope_norm']:+.2f}" if "p_low" in d else ""
        print(f"{n:30s} {d['acc_larger']:.3f} {d['acc_smaller']:.3f} {d['conf']:.3f} {d['r1']:.3f} {d['slope']:+.2f} {ratio:6.2f} {d['d_conf_rms']:.3f} {d['damage']/r['sig_max']:.3f}  | {d['ans_flipped']:.3f} {d['hyp_follow']:.3f} {d['hyp_false']:.3f} {d['hyp_agree']:.3f} {d['hyp_stale_agree']:.3f}{ex}")
