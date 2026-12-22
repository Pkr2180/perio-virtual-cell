"""Logical design analysis. No patient, cell or GEO records. Python 3."""
from itertools import combinations
from collections import defaultdict, Counter

# I persistent inflammatory block, P inadequate progenitor supply,
# C root-side differentiation block, F failed insertion, B failed bone support.
axes = "IPCFB"
def subsets(n):
    return [''.join(c) for k in range(n+1) for c in combinations(axes,k)]
worlds = subsets(5)[1:] # initial attachment failure with one or more restrictions

def simulate(world, stimulus):
    active = set(world).difference(stimulus)
    quiet = 'I' not in active
    available = 'P' not in active
    cementum = quiet and available and 'C' not in active
    bone = quiet and 'B' not in active
    insertion = cementum and bone and 'F' not in active
    return dict(I=quiet,P=available,C=cementum,B=bone,F=insertion)

def observe(world, stimulus, panel):
    state = simulate(world,stimulus)
    return tuple(int(state[k]) for k in panel)

def learner(candidates, stimulus, panel, observed):
    # Exact version-space learning for noiseless logical outcomes only.
    return [w for w in candidates if observe(w,stimulus,panel)==observed]

def observer(candidates, menu, panel):
    # Fixed minimax audit. Return ambiguity and a separating comparison.
    if len(candidates)<2:
        return ('inconsistent' if not candidates else 'unique within model',None)
    scores=[]
    for s in menu:
        counts=Counter(observe(w,s,panel) for w in candidates)
        scores.append((max(counts.values()),len(s),s))
    worst,_,s=min(scores)
    if worst==len(candidates): return 'unresolved',None
    return 'discriminating comparison',s

def run(limit,panel):
    menu=subsets(limit)
    groups=defaultdict(list)
    for w in worlds:
        groups[tuple(observe(w,s,panel) for s in menu)].append(w)
    depths=[]
    for truth in worlds:
        pool=worlds[:]
        depth=0
        while True:
            status,s=observer(pool,menu,panel)
            if s is None: break
            pool=learner(pool,s,panel,observe(truth,s,panel))
            depth+=1
        depths.append(depth)
    print(panel,limit,len(menu),len(groups),max(map(len,groups.values())),max(depths))

print("panel max_changes conditions signatures largest_tie max_adaptive_steps")
for panel in ("F","CBF","IPCBF"):
    for limit in range(6): run(limit,panel)
