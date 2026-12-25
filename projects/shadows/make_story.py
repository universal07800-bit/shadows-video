"""Writes story.json for 'Shadows Choose Their Owners'. usage: python3 projects/shadows/make_story.py (from the studio folder)"""
import json, os, math, re

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
NORM = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
TOK = [NORM(x["w"]) for x in W]
def cue(phrase, nth=0):
    p = [NORM(x) for x in phrase.split()]
    hits = [i for i in range(len(TOK) - len(p) + 1) if TOK[i:i + len(p)] == p]
    return hits[nth]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ------------------------------------------------------------ looks
SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAYL = {"sky": SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
        "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
ECL_SKY = {"top": "#06081a", "horizon": "#2a1838", "gradientHeight": 0.5, "haze": "#3a2040", "hazeHeight": 0.05, "cloudLight": "#2a2040", "cloudDark": "#10101c", "cloudCover": 0.2, "cloudScale": 1.2, "cloudSeed": 2}
ECL = {"sky": ECL_SKY, "fog": {"color": "#1a1630", "density": 0.004},
       "lights": {"hemi": {"sky": "#5a6a9a", "ground": "#20202e", "intensity": 1.5}, "key": {"color": "#a8b8e8", "intensity": 1.6, "from": [0.35, 0.6, 0.8], "shadow": True}},
       "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.4, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0], "gain": [0.95, 0.97, 1.05], "gamma": 1, "vignette": 0}}}
KITCH = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
SCENES = {
    "street": dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=DAYL, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":  dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides=DAYL, shadow={"focus": [0, 0, -4], "extent": 34}),
    "plazaE": dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=ECL, shadow={"focus": [0, 0, -4], "extent": 34}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH, shadow={"focus": [-4, 3, -3], "extent": 26}),
}

# ------------------------------------------------------------ helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
HELD = lambda c: (c, -990)
def cam(target, frm, push=0.12, whip=None, out=None, shake=None, fov=47, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (0.04 if near else push) for i in range(3)]
    if not to: p1[0] += 0.7 * (-1 if len(shots) % 2 else 1)
    keys = ([{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}])
    if out: keys += [{"u": 0.9, "pos": p1, "target": t, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t[0] + out, t[1], t[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def low(x, z, side=2, dist=7, h=1.4, ty=1.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=60: [{"f0": f, "f1": f + n, "ampDeg": [0.1, 0.4], "mode": "alt", "bursts": 2}]
TREMBLE = lambda f=0, n=40: [{"f0": f, "f1": f + n, "ampDeg": [0.25, 0.35], "mode": "random"}]

def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def SH(x, z, side=-1, col="#17171c", y=0.03):
    """a flat person-shaped shadow on the ground, feet at (x, z), lying toward +x (side=1) or -x (side=-1)"""
    return [dict(shape="box", pos=[x + side * 1.3, y, z], size=[2.6, 0.05, 0.9], color=col), dict(shape="box", pos=[x + side * 3.9, y, z], size=[2.8, 0.05, 1.9], color=col),
            dict(shape="box", pos=[x + side * 3.9, y, z + 1.3], size=[2.0, 0.05, 0.5], color=col), dict(shape="box", pos=[x + side * 3.9, y, z - 1.3], size=[2.0, 0.05, 0.5], color=col),
            dict(shape="cyl", pos=[x + side * 6.0, y, z], size=[0.85, 0.05], color=col)]
def TOWER(lit=False, dist=-22, x=15):
    g = {"glow": 2.4} if lit else {}
    it = [dict(shape="box", pos=[x, 17, dist], size=[8, 34, 8], color="#8c8680"), dict(shape="box", pos=[x, 34.5, dist], size=[9.4, 1.2, 9.4], color="#6a645e"),
          dict(shape="cyl", pos=[x, 25, dist + 4.1], size=[3.2, 0.5], color="#efe6d0", rotX=90), dict(shape="box", pos=[x, 25, dist + 4.4], size=[0.25, 2.4, 0.15], color="#222"),
          dict(shape="box", pos=[x, 38, dist], size=[5.4, 5.4, 5.4], color="#ffcf70" if lit else "#2a2a32", **g), dict(shape="box", pos=[x, 41.5, dist], size=[7, 1.2, 7], color="#6a3a30"),
          dict(shape="box", pos=[x, 43, dist], size=[4, 2, 4], color="#6a3a30"), dict(shape="box", pos=[x, 2.4, dist + 4.1], size=[2.6, 4.8, 0.4], color="#4a2e1c")]
    return it
def LAMPPOST(x, z, tilt=0): return [dict(shape="cyl", pos=[x, 5, z], size=[0.3, 10], color="#2a2a30", rotZ=tilt), dict(shape="box", pos=[x + math.sin(math.radians(tilt)) * -5, 10.4, z], size=[1.2, 1.2, 1.2], color="#ffcf70", glow=1.0)]
def LANTERN(x, y, z, glow=1.6): return [dict(shape="box", pos=[x, y, z], size=[0.7, 0.9, 0.7], color="#ffd060", glow=glow), dict(shape="box", pos=[x, y + 0.55, z], size=[0.8, 0.14, 0.8], color="#2a2420"), dict(shape="box", pos=[x, y - 0.5, z], size=[0.8, 0.14, 0.8], color="#2a2420")]
ECLIPSE_SKY = [dict(shape="cyl", pos=[-15, 70, -150], size=[16.5, 1.2], color="#ffe9b0", rotX=90, glow=2.4), dict(shape="cyl", pos=[-15, 70, -148.6], size=[14.2, 1.2], color="#020204", rotX=90)]
FLAME = lambda pos, size=1.2, light=6: {"type": "flame", "pos": list(pos), "size": size, "light": light}
EMBER = lambda c, n=140: {"type": "embers", "count": n, "box": [50, 30, 50], "centre": list(c), "size": 0.16}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0, "seed": seed, **kw}
def TOWN(seed=1, mood="calm", walk=0.35, z0=-60, z1=-16):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-8, z0, 12, z1], 22, "water", 0, seed, **w), crowd([-8, z0, 12, z1], 18, "fire", 0, seed + 7, **w)]
def stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot), dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"), dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030")]
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10)
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(-3, -22, "#e8b83a", -5)
KITCHEN_DRESS = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"),
                 dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"), dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a")]
DRESS = {"street": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaE": PLAZA_DRESS, "kitchen": KITCHEN_DRESS}
SFXGAIN = {}
def S(id, phrase, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), nth=0, **over):
    c = cue(phrase, nth)
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS else [])
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": c, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    sf = [x for x in sfx if os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if sf: s["sfx"] = sf
    shots.append(s)
def shadowOf(items): return props(*items)
def MIX(*lists):
    out = []
    for l in lists: out += l
    return out

# ============================================================ 1. the world
S("world", "In this world", "street", [A("kidA", -4, -8, 20, "happyArcs"), A("kidB", 4, -12, -20, "happyArcs"), A("nell", 0, -4, 0, "bigHappy", clips=[("wave", 5)])],
  wide(0, -10, side=8, dist=32, h=10, whip=-9), crowds=TOWN(1),
  vfx=[shadowOf(MIX(SH(-4, -8, 1), SH(4, -12, -1), SH(0, -4, 1)))], sound="whoosh", sfx=[{"type": "whoosh_air", "at": 0}])
S("seven", "a shadow picks you", "street", [A("nell", 0, -5, 10, "bigHappy", faces=[(cue("a shadow picks you"), "blank")])], med(0, -5, push=0.2),
  vfx=[shadowOf(SH(0, -5, 1))], crowds=TOWN(2), sfx=[{"type": "pop_soft_in", "at": 0}])
S("alive", "You see", "street", [A("kidB", -1, -6, 15, "smug", faces=[(cue("shadows are alive"), "bigHappy")])], med(-1, -6, push=0.2), vfx=[shadowOf(SH(-1, -6, 1))], crowds=TOWN(3))
S("bag", "Some carry your bag", "street", [A("kidA", -2.5, -8, 25, "dotSmile"), A("shTall", 2.2, -8, -25, "deadpan", clips=[("reachForward", -990)])], med(0, -8, push=0.18), crowds=TOWN(4), sfx=[{"type": "pop_soft", "at": 0}])
S("dance", "Some dance when", "street", [A("nell", -2.6, -8, 25, "worried", faces=[(cue("Some dance when"), "happyArcs")]), A("shDance", 2.4, -8, -25, "happyArcs", clips=[("cheerLoop", -990)])], med(0, -8, push=0.18), crowds=TOWN(5), sfx=[{"type": "pop_b", "at": 0}])
S("dogs", "Some chase dogs", "street", [A("shSmall", -5, -4, -80, "angryTalk", path=[{"f": 0, "pos": [-5, -4]}, {"f": 80, "pos": [6, -4]}], clips=[("walk", -990)])], track([-5, 3.5, -4], [-1, 4.2, 8], [11, 0, 0]),
  vfx=[props(dict(shape="box", pos=[6, 0.9, -8], size=[1.2, 1.2, 2.2], color="#c8a070"))], crowds=TOWN(6), sfx=[{"type": "whoosh_short", "at": 0}])
S("rule", "And there's only one rule", "plaza", [A("me", 0, -2, 5, "angryTalk")], close(0, -2, push=0.1, whip=-8), sound="hit", sfx=[{"type": "click", "at": 0}])
S("dark", "Never leave your shadow", "plazaE", [A("me", -2, -4, 20, "worried"), A("shSmall", 3, -4, -20, "blank")], med(0, -4, push=0.2), vfx=[props(*TOWER(False))], sfx=[{"type": "transition", "at": 0}])
S("weird", "But here's the weird part", "plaza", [A("me", 0, -3, 15, "smug", faces=[(cue("But here's the weird part"), "deadpan")])], close(0, -3, push=0.1), vfx=[props(*TOWER(False))])
S("noon", "At noon, every shadow", "plaza", [A("me", -7, 0, 30, "worried"), A("nell", -3, -1, 30, "blank"), A("kidA", 1, 0, -30, "blank")],
  wide(-2, -8, side=-5, dist=28, h=9, ty=9, push=0.2), vfx=[props(*TOWER(False), *SH(-7, 0, 1), *SH(-3, -1, 1), *SH(1, 0, 1), *SH(4, -2, 1), *SH(-9, -5, 1))])

# ============================================================ 2. Lump, Grandpa, Brock
S("lump", "My shadow is called Lump", "street", [A("me", -1, -5, 10, "neutralTalk", faces=[(cue("called Lump"), "dotSmile")], talk=True)], med(-1, -5, push=0.2), vfx=[shadowOf(SH(-1, -5, 1))], crowds=TOWN(7),
  sfx=[{"type": "pop_c", "word": cue("called Lump")}])
S("flat", "He lies flat", "street", [A("me", -1, -5, 20, "deadpan")], low(0, -5, side=1, dist=6.5, h=2.2, ty=0.8), vfx=[shadowOf(SH(-1, -5, 1))], crowds=TOWN(8))
S("bench", "he sleeps under benches", "street", [A("me", 3, -5, -40, "worried", faces=[(cue("under benches"), "deadpan")])], med(1, -5, push=0.18),
  vfx=[props(dict(shape="box", pos=[-2, 1.5, -5], size=[7, 0.5, 2], color="#7a5a3c"), dict(shape="box", pos=[-4.6, 0.7, -5], size=[0.5, 1.4, 1.8], color="#5a4030"), dict(shape="box", pos=[0.6, 0.7, -5], size=[0.5, 1.4, 1.8], color="#5a4030"), *SH(-0.5, -5.3, -1)), ], crowds=TOWN(9))
S("run", "and when I run, he arrives late", "street", [A("me", -6, -4, -80, "scream", path=[{"f": 0, "pos": [-6, -4]}, {"f": 75, "pos": [8, -4]}], clips=[("walk", -990)])], track([-6, 3.5, -4], [-4, 4.2, 9], [14, 0, 0]),
  vfx=[shadowOf(SH(-9, -4, 1))], crowds=TOWN(10), sfx=[{"type": "whoosh_quick", "at": 0}])
S("heels", "But he has never once", "street", [A("me", 0, -4, 0, "dotSmile", faces=[(cue("let go of my heels"), "bigHappy")])], low(0, -4, side=0.5, dist=7.5, h=3.2, ty=2.4), vfx=[shadowOf(SH(0, -4, 1))], crowds=TOWN(11))
S("lantern", "I carry my Grandpa's lantern", "kitchen", [A("grandpa", -4.5, -3, 75, "dotSmile", clips=[("presentPlate", cue("I carry"))]), A("me", -0.5, -3, -75, "bigHappy")],
  cam([-2.5, 4.0, -3], [9, 4.5, 2.5], push=0.15, fov=40), vfx=[props(*LANTERN(-2.4, 3.9, -3, 1.8))], sfx=[{"type": "bell_pop", "at": 0}])
S("daylight", "everywhere, even in daylight", "street", [A("me", 0, -5, 15, "neutralTalk", faces=[(cue("even in daylight"), "smug")], talk=True)], med(0, -5, push=0.2),
  vfx=[props(*LANTERN(1.2, 2.2, -4.3, 1.2)), shadowOf(SH(0, -5, 1))], crowds=TOWN(12))
S("gsays", "because Grandpa always says one thing", "kitchen", [A("grandpa", -2.5, -3, 70, "dotSmile", talk=True)], close(-2.5, -3, side=5, dist=7.5, h=4.8, ty=4.6, push=0.1, fov=40), vfx=[props(*LANTERN(-0.6, 2.6, -2.2, 1.5))])
S("alittle", "A little light means you're never alone", "kitchen", [A("grandpa", -2.5, -3, 70, "bigHappy", faces=[(cue("you're never alone"), "dotSmile")], talk=True)], close(-2.5, -3, side=5.2, dist=7.8, h=4.7, ty=4.6, push=0.1, fov=38),
  vfx=[props(*LANTERN(-0.6, 2.6, -2.2, 2.0))], sfx=[{"type": "pop_soft_in", "at": 0}])
S("brock", "Brock got the biggest shadow", "street", [A("brock", 0, -5, 0, "smug", faces=[(cue("Brock got"), "bigHappy")]), A("shBig", -3.5, -6, 20, "angryFrown")], med(-1, -5.5, push=0.2), crowds=TOWN(13), sound="hit")
S("carts", "It lifts carts", "street", [A("shBig", 0, -7, 0, "angryTalk", clips=[("castUpBoth", cue("It lifts carts"))]), A("brock", 5.5, -6, -30, "smug")], wide(2, -7, side=5, dist=22, h=7, ty=4.5, push=0.15, whip=6),
  vfx=[props(dict(shape="box", pos=[0, 7.5, -7], size=[5, 2, 3], color="#b02a22"), dict(shape="cyl", pos=[-2, 6.2, -5.5], size=[0.8, 0.4], color="#2a2422", rotX=90), dict(shape="cyl", pos=[2, 6.2, -5.5], size=[0.8, 0.4], color="#2a2422", rotX=90))], crowds=TOWN(14), sfx=[{"type": "whoosh_air", "at": 0}])
S("goats", "and scares goats", "street", [A("shBig", -1, -6, 15, "grittedAngry")], med(-1, -6, push=0.2),
  vfx=[props(dict(shape="box", pos=[6, 1.4, -9], size=[1.0, 1.4, 2.0], color="#e8e0d0"), dict(shape="box", pos=[6, 2.4, -8], size=[0.7, 0.8, 0.7], color="#e8e0d0"), dict(shape="box", pos=[9, 1.4, -12], size=[1.0, 1.4, 2.0], color="#c8b8a0"))], crowds=TOWN(15))
S("puddle", "Brock calls me Puddle", "street", [A("brock", 2.5, -5, -55, "smug", talk=True, faces=[(cue("calls me Puddle"), "laugh")]), A("me", -2.5, -5, 55, "worried", faces=[(cue("calls me Puddle"), "deadpan")])], cam([0, 4.1, -5], [0, 4.4, 8.5], push=0.15), crowds=TOWN(16), sfx=[{"type": "camera_shutter", "at": 0}])
S("everyone", "and now everyone calls me", "street", [A("me", 0, -5, 0, "deadpan", faces=[(cue("calls me Puddle", 1), "blank")])], close(0, -5, push=0.1, whip=7),
  crowds=[crowd([-10, -14, 12, -8], 16, "water", 0, 20, mood="stunned", walk=0.1), crowd([-10, -14, 12, -8], 14, "fire", 0, 21, mood="cheer", walk=0.1)], sfx=[{"type": "whoosh_short", "at": 0}])

# ============================================================ 3. the eclipse
S("eclipse", "Then came the eclipse", "plazaE", [A("me", 0, -3, 0, "hollowShock")], cam([0, 40, -80], [0, 6, 20], to=[0, 8, 16], fov=60, shake=RUMBLE(0, 60)),
  vfx=[props(*TOWER(False), *ECLIPSE_SKY)], sound="hit", sfx=[{"type": "riser_fear", "at": 0, "lead": 3.0, "gain": -2}, {"type": "transition", "at": 0}])
S("moon", "The moon sat down on the sun", "plazaE", [], cam([-15, 60, -150], [0, 6, 10], to=[0, 6.5, 8], fov=70, shake=RUMBLE(0, 50)), vfx=[props(*ECLIPSE_SKY, *TOWER(False)), EMBER((0, 15, -40), 60)])
S("black", "and noon went black", "plazaE", [A("me", -3, -3, 15, "hollowShock"), A("nell", 3, -4, -20, "scream"), A("kidA", 0, -8, 0, "worried")], wide(0, -4, side=0, dist=18, h=6, ty=4.5, push=0.15, shake=TREMBLE(0, 40)), vfx=[props(*TOWER(False))], crowds=TOWN(30, "worried", 0.1, -40, -14))
S("rise", "Every shadow stood up", "plazaE", [A("me", -4, -3, 20, "hollowShock"), A("shTall", 0.8, -3.5, 0, "blank", clips=[("rest", 0)]), A("nell", 4, -3, -20, "hollowShock")], med(0, -3, dist=13, push=0.2), vfx=[props(*TOWER(False))], sfx=[{"type": "pop_b", "at": 0}])
S("tall", "the tall ones", "plazaE", [A("shTall", 0, -3, 0, "angryFrown")], close(0, -3, push=0.1), vfx=[props(*TOWER(False))])
S("small", "the small ones", "plazaE", [A("shSmall", 0, -3, 10, "blank")], close(0, -3, push=0.1, whip=4), vfx=[props(*TOWER(False))], sfx=[{"type": "pop_soft", "at": 0}])
S("dancing", "the dancing ones", "plazaE", [A("shDance", 0, -3, -10, "happyArcs", clips=[("cheerLoop", -990)])], close(0, -3, push=0.1, whip=-4), vfx=[props(*TOWER(False))], sfx=[{"type": "pop_c", "at": 0}])
S("walk", "They turned toward the clock tower", "plazaE",
  [A("shTall", -6, 2, -90, "angryFrown", path=[{"f": 0, "pos": [-6, 2]}, {"f": 90, "pos": [6, -8]}], clips=[("walk", -990)]), A("shSmall", -8, -2, -90, "blank", path=[{"f": 0, "pos": [-8, -2]}, {"f": 90, "pos": [4, -10]}], clips=[("walk", -990)]),
   A("shDance", -4, -5, -90, "happyArcs", path=[{"f": 0, "pos": [-4, -5]}, {"f": 90, "pos": [8, -12]}], clips=[("walk", -990)])],
  cam([2, 4, -4], [-6, 5, 14], to=[0, 5, 12]), vfx=[props(*TOWER(False))], sfx=[{"type": "whoosh_air", "at": 0}])
S("dragged", "and they dragged us along", "plazaE",
  [A("shTall", 0, -4, -90, "angryFrown", path=[{"f": 0, "pos": [0, -4]}, {"f": 100, "pos": [8, -9]}], clips=[("walk", -990)]), A("me", -3.5, -4, 270, "scream", path=[{"f": 0, "pos": [-3.5, -4]}, {"f": 100, "pos": [4.5, -9]}], clips=[("armsUp", -990)]),
   A("shSmall", 2, 0, -90, "blank", path=[{"f": 0, "pos": [2, 0]}, {"f": 100, "pos": [10, -5]}], clips=[("walk", -990)]), A("nell", -1.5, 0, 270, "scream", path=[{"f": 0, "pos": [-1.5, 0]}, {"f": 100, "pos": [6.5, -5]}], clips=[("armsUp", -990)])],
  track([0, 3.5, -5], [-2, 4.5, 12], [6, 0, -3], shake=RUMBLE(0, 90)), vfx=[props(*TOWER(False))], sfx=[{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -6}], sound="hit")
S("lamppost", "Brock grabbed a lamppost", "plazaE", [A("brock", -2, -4, 0, "grittedAngry", clips=[("reachForward", cue("grabbed a lamppost"))]), A("shBig", 4, -4, -90, "angryFrown", path=[{"f": 0, "pos": [4, -4]}, {"f": 70, "pos": [6.5, -5]}], clips=[("walk", -990)])],
  med(1, -4, push=0.2), vfx=[props(*LAMPPOST(-0.2, -4.5), *TOWER(False))])
S("pulled", "His shadow pulled", "plazaE", [A("shBig", 3, -4, -90, "grittedAngry", clips=[("reachForward", 0)]), A("brock", -1.5, -4, 270, "scream", clips=[("armsUp", -990)])], close(1, -4, side=2, dist=9, push=0.12, shake=TREMBLE(0, 30)), vfx=[props(*LAMPPOST(-0.2, -4.5), *TOWER(False))])
S("bent", "The lamppost bent", "plazaE", [A("brock", -1.5, -4, 270, "scream", clips=[("armsUp", -990)])], med(0, -4, push=0.12, shake=IMPACT(20)), vfx=[props(*LAMPPOST(-0.2, -4.5, 24), *TOWER(False))], sound="hit", sfx=[{"type": "thunder", "at": 20, "gain": -6}])
S("slide", "He let go and slid away", "plazaE", [A("brock", -1.5, -4, 90, "scream", path=[{"f": 0, "pos": [-1.5, -4]}, {"f": 60, "pos": [9, -10]}], clips=[("armsUp", -990)])], track([-1.5, 3.5, -4], [-4, 4, 11], [10, 0, -6]), vfx=[props(*TOWER(False))], sfx=[{"type": "whoosh_air", "at": 0}])
S("mayor", "The mayor shouted", "plazaE", [A("mayor", 0, -3, 5, "angryTalk", clips=[("handUpQuick", cue("The mayor shouted"))], talk=True)], close(0, -3, push=0.1), vfx=[props(*TOWER(False))])
S("hear", "But shadows can't hear", "plazaE", [A("shTall", 0, -3, 10, "deadpan"), A("mayor", -4, -4, 60, "worried")], med(-1.5, -3.5, push=0.2), vfx=[props(*TOWER(False))], sfx=[{"type": "click", "at": 0}])
S("nell", "Nell lit every candle", "plazaE", [A("nell", 0, -3, 10, "bigHappy", faces=[(cue("candle she owned"), "worried")], clips=[("pointUp", cue("Nell lit"))])], med(0, -3, push=0.2),
  vfx=[FLAME([-1.6, 2.2, -2.5], 1.2, 5), FLAME([1.8, 2.4, -2.2], 1.2, 5), FLAME([0.2, 6.6, -2], 1.0, 4), props(*TOWER(False))], sfx=[{"type": "pop_soft_in", "at": 0}])
S("longer", "and the shadows only grew longer", "plazaE", [A("shTall", -6, -4, -90, "angryFrown", path=[{"f": 0, "pos": [-6, -4]}, {"f": 90, "pos": [8, -9]}], clips=[("walk", -990)]), A("shDance", -9, -2, -90, "angryFrown", path=[{"f": 0, "pos": [-9, -2]}, {"f": 90, "pos": [5, -8]}], clips=[("walk", -990)]),
  A("nell", -2, -3, 270, "worried", path=[{"f": 0, "pos": [-2, -3]}, {"f": 90, "pos": [11, -9]}])], track([0, 3.5, -5], [-3, 6, 13], [8, 0, -3]),
  vfx=[FLAME([-3, 2.2, -2.5], 1.2, 5), props(*TOWER(False))], sound="whoosh")
S("nobody", "Nobody could stop them", "plazaE", [A("brock", -2, -4, 0, "worried"), A("mayor", 2, -4, 0, "blank")], wide(0, -6, side=0, dist=20, h=7, ty=4.5, push=0.15), vfx=[props(*TOWER(False))], crowds=TOWN(40, "panic", 0.5, -34, -10))
S("strong", "Not the strong ones", "plazaE", [A("brock", 0, -3, 0, "hollowShock")], close(0, -3, push=0.1), vfx=[props(*TOWER(False))])
S("loud", "Not the loud ones", "plazaE", [A("mayor", 0, -3, 0, "scream")], close(0, -3, push=0.1, whip=5), vfx=[props(*TOWER(False))], sfx=[{"type": "whoosh_short", "at": 0}])
S("dog", "Not even the mayor's dog", "plazaE", [A("mayor", -2.5, -3, 70, "nervous")], med(0, -3, push=0.2),
  vfx=[props(dict(shape="box", pos=[2, 1.0, -3], size=[0.9, 1.0, 2.0], color="#8a5a3a"), dict(shape="box", pos=[2, 1.8, -1.8], size=[0.8, 0.8, 0.8], color="#8a5a3a"), dict(shape="box", pos=[2, 0.03, -3], size=[0.9, 0.05, 2.0], color="#0c0c10"), *TOWER(False))])

# ============================================================ 4. Lump does not move
S("except", "Except me", "plazaE", [A("me", 0, -3, 0, "hollowShock", faces=[(cue("Except me"), "blank")])], close(0, -3, push=0.1), vfx=[props(*SH(0, -3, 1, "#0c0c10"), *TOWER(False))], sfx=[{"type": "transition", "at": 0}], sound="hit")
S("lumpflat", "Lump lay flat on the cobbles", "plazaE", [A("me", 0, -3, 15, "worried")], low(0, -3, side=1, dist=7, h=2.4, ty=0.8), vfx=[props(*SH(0, -3, 1, "#0c0c10"), *TOWER(False))])
S("glad", "and for once I was glad", "plazaE", [A("me", 0, -3, 15, "smug", faces=[(cue("he was lazy"), "bigHappy")], talk=True)], med(0, -3, push=0.2), vfx=[props(*SH(0, -3, 1, "#0c0c10"), *TOWER(False))])
S("lookup", "I looked up", "plazaE", [A("me", 0, -3, 0, "blank", look=[0, -0.05])], cam([6, 12, -22], [0, 5, 6], to=[5, 16, 0], push=0.0), vfx=[props(*TOWER(False))], sound="whoosh", sfx=[{"type": "whoosh_air", "at": 0}])
S("dark2", "The tower stood dark", "plazaE", [A("me", -1.5, 2, 0, "worried")], cam([15, 36, -22], [8, 3, 12], to=[10, 8, 6], fov=62), vfx=[props(*TOWER(False))], sfx=[{"type": "riser", "at": 0, "lead": 1.84}])
S("reach", "and every shadow in town", "plazaE", [A("shTall", -3, -6, -90, "blank", clips=[("reachForward", -990)]), A("shSmall", 0, -8, -90, "blank", clips=[("reachForward", -990)]), A("shDance", -6, -10, -90, "blank", clips=[("reachForward", -990)]), A("shBig", 3, -11, -90, "blank", clips=[("reachForward", -990)])],
  wide(2, -8, side=-8, dist=26, h=6, ty=6, push=0.2), vfx=[props(*TOWER(False))])

# ============================================================ 5. the reframe
S("understood", "That's when I understood", "plazaE", [A("me", 0, -3, 5, "hollowShock", faces=[(cue("when I understood"), "bigHappy")])], close(0, -3, push=0.1), vfx=[props(*TOWER(False))], sfx=[{"type": "riser_burst", "at": 0, "lead": 2.31, "gain": -4}], sound="hit")
S("dontrun", "Shadows don't run from the dark", "plazaE", [A("shTall", -6, -4, -90, "blank", path=[{"f": 0, "pos": [-6, -4]}, {"f": 70, "pos": [5, -8]}], clips=[("walk", -990)]), A("shSmall", -9, -2, -90, "blank", path=[{"f": 0, "pos": [-9, -2]}, {"f": 70, "pos": [2, -7]}], clips=[("walk", -990)])],
  track([0, 3.5, -5], [-4, 5, 12], [4, 0, -2]), vfx=[props(*TOWER(False))])
S("light", "they run to the light", "plazaE", [A("me", 0, -3, 0, "dotSmile")], close(0, -3, push=0.1), vfx=[props(*LANTERN(1.4, 3.2, -2.2, 2.2), *TOWER(False)), FLAME([1.4, 3.3, -2.2], 0.7, 8)], sfx=[{"type": "bell_pop", "at": 0}])
S("holding", "Seven years ago, Lump picked me", "street", [A("me", 0, -5, 10, "bigHappy", clips=[("presentPlate", cue("because I was holding one"))])], med(0, -5, push=0.18),
  vfx=[props(*LANTERN(1.0, 2.2, -4.3, 1.6), *SH(0, -5, 1))], crowds=TOWN(50), sound="whoosh", sfx=[{"type": "transition", "at": 0}])
S("never", "A little light means you're never alone", "plazaE", [A("me", 0, -3, 5, "dotSmile", talk=False)], close(0, -3, push=0.1),
  vfx=[props(*LANTERN(1.5, 3.2, -2.2, 2.4), *TOWER(False)), FLAME([1.5, 3.3, -2.2], 0.8, 9)], nth=1, sfx=[{"type": "pop_soft_in", "at": 0}])

# ============================================================ 6. the climb
S("door", "The tower door was locked", "plazaE", [A("me", 10, 3, 0, "worried")], cam([15, 3.5, -18], [11, 4, 6], push=0.15), vfx=[props(*TOWER(False))], sound="hit")
S("punch", "Brock's shadow punched it", "plazaE", [A("shBig", 15, -14, 0, "grittedAngry", clips=[("castForward", cue("punched it"))])], cam([15, 4, -14], [12, 4.5, 4], push=0.12, shake=IMPACT(32)), vfx=[props(*TOWER(False))], sfx=[{"type": "thunder", "at": 32, "gain": -8}])
S("nothing", "Nothing", "plazaE", [A("shBig", 15, -14, 180, "deadpan")], cam([15, 4, -14], [13, 4.5, 2], push=0.1), vfx=[props(*TOWER(False))])
S("ladder", "Then Lump slid off the ground", "plazaE", [A("me", 12.5, -12, 0, "blank")],
  cam([15, 6, -17], [11, 4.5, 3], to=[12, 14, -3], push=0.0), vfx=[props(*TOWER(False), *[dict(shape="box", pos=[15 + dx, y, -17.6], size=[0.35, 0.7, 0.1], color="#0c0c10") for y in range(2, 40, 2) for dx in (-0.9, 0.9)],
  *[dict(shape="box", pos=[15, y, -17.6], size=[2, 0.3, 0.1], color="#0c0c10") for y in range(3, 40, 2)])], sfx=[{"type": "whoosh_air", "at": 0}])
S("up1", "Up, up, up", "plazaE", [], cam([15, 8, -18], [14, 3, -6], to=[14, 6, -6], push=0.0), vfx=[props(*TOWER(False), *LANTERN(15, 4, -17.0, 1.6)), FLAME([15, 4.1, -17.0], 0.6, 8)], sfx=[{"type": "whoosh_quick", "at": 0}])
S("up", "Up, up, up", "plazaE", [], cam([15, 12, -18], [14, 6, -6], to=[14, 22, -6], push=0.0), vfx=[props(*TOWER(False), *LANTERN(15, 16, -17.0, 1.6)), FLAME([15, 16.1, -17.0], 0.7, 9)], sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "loading_soft", "at": 0, "gain": -6}])
S("slip", "I climbed him one step", "plazaE", [], cam([15, 22, -18], [14, 14, -6], to=[14, 28, -6], push=0.0, shake=TREMBLE(40, 30)), vfx=[props(*TOWER(False), *LANTERN(15, 24, -17.0, 1.6)), FLAME([15, 24.1, -17.0], 0.7, 9)])
S("caught", "Lump caught my heels", "plazaE", [], cam([15, 26, -18], [13, 20, -4], to=[14, 24, -6], push=0.0, shake=IMPACT(0)), vfx=[props(*TOWER(False), *LANTERN(15, 26, -17.0, 1.6), *[dict(shape="box", pos=[15, 25, -17.6], size=[1.4, 0.6, 0.1], color="#0c0c10")]), FLAME([15, 26.1, -17.0], 0.7, 9)], sound="hit", sfx=[{"type": "click", "at": 0}])
S("top", "At the top, I lifted", "plazaE", [], cam([15, 37, -18], [12, 33, -6], to=[14, 36, -8], push=0.0), vfx=[props(*TOWER(False), *LANTERN(15, 34.5, -17.0, 2.0)), FLAME([15, 34.6, -17.0], 0.8, 10)], sfx=[{"type": "riser_burst", "at": 0, "lead": 0.0, "gain": -4}])
S("wick", "and touched the flame to the wick", "plazaE", [], cam([15, 38, -19], [14, 38, -8], push=0.2), vfx=[props(*TOWER(False), *LANTERN(15.8, 36.4, -18, 2.0)), FLAME([15, 38, -19.5], 1.4, 12)], sfx=[{"type": "click", "at": 0}])
S("whoosh", "Whoosh", "plazaE", [], cam([15, 38, -19], [12, 36, -4], to=[13, 40, -6], push=0.0, shake=IMPACT(0)), vfx=[props(*TOWER(True)), FLAME([15, 38, -19.5], 3.0, 16), EMBER((15, 36, -19), 160)], sound="hit", sfx=[{"type": "fire", "at": 0, "dur": "shot", "gain": -4}, {"type": "whoosh_air", "at": 0}])
S("blazed", "The great lantern blazed", "plazaE", [A("me", 3, -4, 0, "bigHappy")], wide(10, -10, side=-6, dist=34, h=9, ty=14, push=0.12), vfx=[props(*TOWER(True)), FLAME([15, 38, -19.5], 3.0, 18), EMBER((15, 30, -19), 200)], sfx=[{"type": "fire", "at": 0, "dur": "shot", "gain": -6}])
S("stopped", "every shadow stopped", "plazaE", [A("shTall", 8, -8, -90, "blank"), A("shSmall", 6, -11, -90, "blank"), A("shDance", 10, -12, -90, "blank"), A("shBig", 4, -6, -90, "blank")], med(7, -9, dist=13, push=0.15),
  vfx=[props(*TOWER(True)), FLAME([15, 38, -19.5], 3.0, 18)])

# ============================================================ 7. coda
S("below", "Everyone gathered below", "plazaE", [A("brock", -2, -3, 0, "blank"), A("nell", 2, -3, 0, "bigHappy"), A("mayor", 0, -6, 0, "dotSmile")], wide(0, -4, side=0, dist=18, h=6, ty=5, push=0.15, to=[0, 6, 10]),
  vfx=[props(*TOWER(True)), FLAME([15, 38, -19.5], 3.0, 18)], crowds=[crowd([-9, -16, 11, -6], 30, "water", 0, 60, mood="stunned", walk=0), crowd([-9, -16, 11, -6], 24, "fire", 0, 61, mood="stunned", walk=0)])
S("moonmoved", "Then the moon moved", "plaza", [A("me", 0, -3, 0, "bigHappy")], cam([0, 3.8, -3], [2, 4.2, 9], to=[1, 4.5, 8], fov=50), vfx=[props(*TOWER(True))], sound="whoosh", sfx=[{"type": "transition", "at": 0}, {"type": "whoosh_air", "at": 0}])
S("sunback", "the sun came back", "plaza", [A("nell", -3, -3, 15, "bigHappy", clips=[("cheerLoop", -990)]), A("kidA", 3, -4, -15, "bigHappy", clips=[("cheerLoop", -990)]), A("me", 0, -2, 0, "laugh")],
  wide(0, -4, side=3, dist=20, h=7, ty=5, push=0.15, whip=-8), vfx=[props(*TOWER(True))], crowds=TOWN(70, "cheer", 0.2, -40, -12), sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -4}])
S("home", "and every shadow walked home", "street",
  [A("kidA", -2, -4, 20, "dotSmile"), A("shSmall", 6, -4, 270, "happyArcs", path=[{"f": 0, "pos": [6, -4]}, {"f": 80, "pos": [-0.4, -4]}], clips=[("walk", -990)]), A("nell", 3.5, -6, -20, "dotSmile")],
  med(1, -5, dist=13, push=0.2), crowds=TOWN(71), vfx=[shadowOf(SH(3.5, -6, 1))])
S("cat", "quiet as a cat", "street", [A("me", 0, -4, 5, "dotSmile")], med(0, -4, push=0.2), vfx=[shadowOf(SH(0, -4, 1)), props(dict(shape="box", pos=[6, 0.7, -8], size=[0.8, 0.8, 1.6], color="#3a3a40"), dict(shape="box", pos=[6, 1.3, -7.2], size=[0.6, 0.6, 0.6], color="#3a3a40"))], crowds=TOWN(72))
S("brocklook", "Brock looked at me", "street", [A("brock", 2, -4, -70, "blank"), A("me", -2.5, -4, 70, "neutralTalk")], cam([0, 4.1, -4], [0, 4.3, 8.5], push=0.15), crowds=TOWN(73), vfx=[props(*LANTERN(-1.2, 2.2, -3.4, 1.0))])
S("thanks", "Thanks, Puddle", "street", [A("brock", 0, -4, 0, "bigHappy", talk=True)], close(0, -4, push=0.1), crowds=TOWN(74), sfx=[{"type": "bell_pop", "at": 0}])
S("lanterns", "Now every kid in town", "street", [A("kidA", -4, -7, 20, "bigHappy"), A("kidB", 3.5, -8, -20, "bigHappy"), A("nell", 0, -5, 0, "bigHappy"), A("brock", 6, -10, -30, "dotSmile")],
  wide(0, -8, side=3, dist=24, h=8, ty=4.5, push=0.15, whip=6), vfx=[props(*LANTERN(-2.8, 2.2, -6.5, 1.3), *LANTERN(2.3, 2.2, -7.5, 1.3), *LANTERN(1.4, 2.2, -4.3, 1.3), *LANTERN(4.8, 2.2, -9.5, 1.3))],
  crowds=TOWN(75, "cheer", 0.3, -50, -14), sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -8}, {"type": "pop_b", "at": 0}])
S("lamp", "Nobody calls me Puddle", "street", [A("me", 0, -4, 5, "bigHappy", talk=True, faces=[(cue("they call me Lamp"), "laugh")])], close(0, -4, push=0.1), vfx=[props(*LANTERN(1.4, 2.2, -3.4, 1.3))], crowds=TOWN(76))
S("lumpstill", "And Lump still won't stand up", "street", [A("me", 0, -4, 15, "deadpan", faces=[(cue("Lump still"), "dotSmile")])], low(0, -4, side=1.5, dist=8, h=3.5, ty=1.8, push=0.12),
  vfx=[shadowOf(SH(0, -4, 1)), props(*LANTERN(1.2, 2.2, -3.4, 1.0))], crowds=TOWN(77), sound="hit")

# drop the placeholder from a disabled shot
shots[:] = [s for s in shots if s]
# unique, ordered cues
shots.sort(key=lambda s: s["cue"])
seen = set()
for s in shots:
    while s["cue"] in seen: s["cue"] += 1
    seen.add(s["cue"])
story = {"audio": "audio/shadows.wav", "names": ["Lump", "Grandpa", "Grandpa's", "Brock", "Brock's", "Puddle", "Nell", "Lamp", "Seven"], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots; first words:", [s["cue"] for s in shots][:6], "last cue", shots[-1]["cue"], "of", len(W))
