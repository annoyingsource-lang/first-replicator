"""One-sided completeness check for the word lists, sharing no solver code: a random walk. Start from a
random list; while some entry is wrong, pick one wrong entry at random and correct it (which may make
others wrong). Collect every list that comes to rest. Each one must already be in results/reflexicons_k0.txt."""
import random,string,sys
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="x x twenty thirty forty fifty sixty seventy eighty ninety".split()
def name(n): return ONES[n] if n<20 else TENS[n//10]+("-"+ONES[n%10] if n%10 else "")
def describe(t): return ", ".join(f"{name(t.count(a))} {a}"+("'s" if t.count(a)>1 else "") for a in string.ascii_lowercase if t.count(a))
known={l.split(" : ",1)[1].strip() for l in open("results/reflexicons_k0.txt") if " : " in l}
random.seed(8);found={};AZ=string.ascii_lowercase
def text(cl): return ", ".join(f"{name(n)} {a}"+("'s" if n>1 else "") for a,n in sorted(cl.items()))
for trial in range(int(sys.argv[1]) if len(sys.argv)>1 else 400):
    cl={a:random.randint(1,25) for a in random.sample("efghilnorstuvwxy",random.randint(8,16))}
    for _ in range(4000):
        t=text(cl);wrong=[a for a in AZ if t.count(a)!=cl.get(a,0)]
        if not wrong: found[t]=found.get(t,0)+1;break
        a=random.choice(wrong);n=t.count(a)
        if n: cl[a]=n
        else: del cl[a]
print("self-describing lists reached:",len(found),"; all already known to the exhaustive search:",all(f in known for f in found))
for f,n in sorted(found.items(),key=lambda x:-x[1]): print(n,f in known,f)
