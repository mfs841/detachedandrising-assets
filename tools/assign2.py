# n -> (source, index, fx, zoom, ybias, look, why)
import json, os, subprocess
S="/tmp/claude-0/-home-claude/589f32e8-7fa2-5dd5-9df6-40874241476a/scratchpad"
A = {
 2:("commons",92,.5,1,.45,"painting","Quiet room, figure turned away: silence says it"),
 3:("kansas",8,.45,1,.35,"bw-film","Man fixated on the phone"),
 4:("designfo",67,.5,1,.4,"color-film","She's already laughing in someone else's car"),
 5:("haveitol",45,.6,1.1,.35,"bw-film","Her on the phone, calling to vent"),
 10:("cco2",44,.5,1,.35,"color-film","Drinking alone at the bar on a weekend night"),
 7:("commons",32,.5,1.3,.55,"painting","Bellows boxing painting: put the pain in training"),
 8:("tears",35,.5,1,.35,"modern-film","Still facing her, still caught up"),
 13:("commons",94,.5,1,.5,"painting","A clean, ordered room: the reset"),
 6:("scarlet",48,.5,1,.35,"bw-film","Reaching for her while she looks past him"),
 11:("nothingsacred",63,.5,1,.35,"color-film","Man at his desk over the city, building"),
 12:("commons",26,.5,1,.4,"painting","Munch's Melancholy: alone on the shore, choose to build"),
 9:("commons",37,.5,1,.45,"illustration","Paying the ferryman: closure you keep paying for"),
 14:("scarlet",34,.5,1,.35,"bw-film","Eager man, she's already turned away"),
 15:("royalwedding",34,.5,1,.35,"color-film","Explaining himself at the bar; nobody is really listening"),
 16:("commons",0,.5,1,.6,"photo","Earth from the moon: a new perspective"),
 17:("kansas",68,.5,1,.3,"bw-film","Lighting a cigarette, composed: feel it, choose anyway"),
 18:("designfo",5,.5,1,.4,"color-film","She's reading his message"),
 19:("sintel",46,.5,1,.5,"animation","Lone figure walking off into the sunset"),
 20:("royalwedding",12,.5,1,.35,"color-film","Woman in red: the flags were there"),
 21:("commons",21,.5,1,.3,"painting","Friedrich's Wanderer: mastery above the fog"),
 22:("theman",30,.5,1,.35,"bw-film","Out with someone new on the street"),
 23:("commons",76,.5,1,.5,"painting","Hopper's lone house: the holidays alone"),
 24:("commons",90,.5,1,.3,"illustration","Kabuki warrior print: composure commands the room"),
 25:("commons",33,.5,1,.45,"painting","Bellows fighters: muscle that never leaves you"),
 26:("tears",53,.5,1,.35,"modern-film","Young man building in his workshop: you're the project"),
 27:("commons",88,.5,1,.5,"illustration","The Great Wave: hold the line through it"),
 28:("commons",18,.5,1,.4,"painting","Man writing at his desk"),
}
idxf = {"commons":"sheets4_commons.idx.txt","kansas":"sheets/kansas.jpg.idx.txt","designfo":"sheets/designfo.jpg.idx.txt",
 "haveitol":"sheets/haveitol.jpg.idx.txt","cco2":"sheets/cco2.jpg.idx.txt","scarlet":"sheets/scarlet.jpg.idx.txt",
 "theman":"sheets/the-man.jpg.idx.txt","tears":"sheets3_tears-of-steel.jpg.idx.txt","nothingsacred":"sheets3_nothing-sacred-1937_2024.jpg.idx.txt",
 "sintel":"sheets3_sintel.jpg.idx.txt","royalwedding":"sheets3_royal_wedding.jpg.idx.txt"}
dirs = {"commons":"commons/img","tears":"libwork3/keep","nothingsacred":"libwork3/keep","sintel":"libwork3/keep","royalwedding":"libwork3/keep"}
out={}
for n,(src,i,fx,z,yb,look,why) in sorted(A.items()):
    m=dict(l.split("\t") for l in open(f"{S}/{idxf[src]}").read().strip().split("\n"))
    f=m[str(i)].strip(); d=dirs.get(src,"libwork/keep")
    subprocess.run(["python3",f"{S}/lib/grade.py",f"{S}/{d}/{f}",f"{S}/covers2/{n:02d}.jpg",str(fx),str(z),str(yb)],check=True)
    out[n]={"file":f,"dir":d,"look":look,"why":why}
json.dump(out,open(f"{S}/covers2/map.json","w"),indent=1)
from collections import Counter; print(Counter(v["look"] for v in out.values()))
