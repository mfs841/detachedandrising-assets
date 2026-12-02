# post n -> (sheet prefix, index, focus_x, zoom, y_bias)
import csv, os, subprocess, sys
A = {
 2:("kansas",12,.5,1,.35), 3:("kansas",8,.45,1,.35), 4:("designfo",67,.5,1,.4), 5:("haveitol",45,.6,1.1,.35),
 10:("cco2",44,.5,1,.35), 7:("designfo",69,.5,1,.5), 8:("scarlet",22,.5,1,.35), 13:("haveitol",0,.5,1,.4),
 6:("scarlet",48,.5,1,.35), 11:("the-man",41,.5,1,.4), 12:("kansas",11,.5,1,.35), 9:("the-man",32,.5,1,.35),
 14:("scarlet",34,.5,1,.35), 15:("scarlet",57,.5,1,.35), 16:("designfo",8,.5,1,.4), 17:("kansas",68,.5,1,.3),
 18:("designfo",5,.5,1,.4), 19:("the-man",33,.5,1,.35), 20:("cco2",31,.5,1,.35), 21:("kansas",15,.5,1,.3),
 22:("the-man",30,.5,1,.35), 23:("cco2",39,.5,1,.35), 24:("scarlet",55,.5,1,.3), 25:("the-man",4,.5,1,.4),
 26:("designfo",12,.5,1,.35), 27:("detour",15,.5,1.3,.0), 28:("scarlet",14,.5,1,.4),
}
S = "/tmp/claude-0/-home-claude/589f32e8-7fa2-5dd5-9df6-40874241476a/scratchpad"
idx = {}
for p in ["kansas","designfo","haveitol","cco2","scarlet","the-man","charade","detour"]:
    pre = {"detour":"detour1945"}.get(p, p)
    for line in open(f"{S}/sheets/{pre}.jpg.idx.txt"):
        i, f = line.split(); idx[(p, int(i))] = f
os.makedirs(f"{S}/covers", exist_ok=True)
out = {}
for n, (p, i, fx, z, yb) in sorted(A.items()):
    f = idx[(p, i)]
    subprocess.run(["python3", f"{S}/lib/grade.py", f"{S}/libwork/keep/{f}", f"{S}/covers/{n:02d}.jpg", str(fx), str(z), str(yb)], check=True)
    out[n] = f
import json; json.dump(out, open(f"{S}/covers/map.json","w"), indent=1)
print(len(out))
