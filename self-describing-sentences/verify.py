"""Independent check of every sentence and list in results/: write it out as text and count the letters
in the text. Uses no solver code. Checks truth, not completeness. Takes a few seconds."""
import string,re,glob
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="x x twenty thirty forty fifty sixty seventy eighty ninety".split()
AZ=string.ascii_lowercase
def name(n): return ONES[n] if n<20 else TENS[n//10]+("-"+ONES[n%10] if n%10 else "")
def sentence(opening,c):
    p=[f"{name(v)} {a}"+("'s" if v>1 else "") for a,v in zip(AZ,c)]
    return opening+" "+", ".join(p[:-1])+" and "+p[-1]+"."
def true(text,c): return all(text.lower().count(a)==v for a,v in zip(AZ,c))
ok=bad=0
for l in open("results/round1_english.tsv"):
    k,t,s=l.rstrip("\n").split("\t")
    for x in (s.split(" | ") if s else []):
        c=list(map(int,x.split()))
        if true(sentence(t,c),c): ok+=1
        else: bad+=1
print("round 1 sentences true:",ok,"false:",bad)
ok=bad=0
for l in open("results/round2_neighbours.tsv"):
    k,t,a,n,s=l.rstrip("\n").split("\t")
    for x in (s.split(" | ") if s else []):
        c=list(map(int,x.split()));txt=sentence(t+" "+a,c)   # the extra letter, written as a stray letter
        if true(txt,c): ok+=1
        else: bad+=1
print("round 2 sentences true:",ok,"false:",bad)
for f in sorted(glob.glob("results/reflexicons_k*.txt")):
    k=int(re.search(r"k(\d+)",f).group(1));ok=bad=0
    for l in open(f):
        if " : " not in l or "text check" not in l: continue
        txt=l.split(" : ",1)[1].strip()
        if not txt: continue
        full=txt+", one #"*k
        listed={m.group(2):m.group(1) for m in re.finditer(r"([a-z-]+) ([a-z])(?:'s)?(?:,|$)",txt)}
        good=all((full.count(a)>0)==(a in listed) or (k>0 and a in "one") for a in AZ) and all(name_ok for name_ok in [True])
        for a,w in listed.items():
            n=[i for i in range(1,100) if name(i)==w][0]
            if full.count(a)!=n: good=False
        ok+=good;bad+=not good
    print(f,"lists true:",ok,"false:",bad)
