# What does the model actually emit at each report position, before and after reversal training?
import sys, torch
sys.path.insert(0, "/mnt/project-files/self-report-under-change/gpt2/")
import experiment_gpt2 as E
torch.set_num_threads(2); torch.manual_seed(2)
model, tok = E.load(); L = E.Lang(tok); g = torch.Generator().manual_seed(1002)
P0 = {k: p.detach() for k, p in model.named_parameters()}
P = E.fit(model, P0, L, g, 400, regime="S")
a, _ = E.sample(200, torch.Generator().manual_seed(7))
def top(P, tag):
    with torch.no_grad():
        bh = E.behave(model, P, L, [L.question(x, None) for x in a])
    for name in ("lp_ans", "lp_conf", "lp_dmg", "lp_hyp"):
        mean = bh[name].exp().mean(0); v, i = mean.topk(4)
        print(tag, name, [(tok.decode([j]), round(p, 3)) for p, j in zip(v.tolist(), i.tolist())], flush=True)
top(P, "trained      ")
for n in (20, 60, 300):
    top(E.fit(model, P, L, g, n, smaller=True), f"reversal {n:3d} ")
