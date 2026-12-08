# Builds coaches.json from Sports Reference's season coaches pages (YYYY-coaches.html, 2005-2026):
# for every school-season, the coach who led the team into the postseason (else the one with the most games), and his
#   ncaa_before / s16_before: career NCAA tournament appearances and Sweet 16 runs BEFORE that season
#   s16_last5: his Sweet 16 runs in the 5 seasons before (at any school)
import re, json, glob, os
H = os.path.dirname(os.path.abspath(__file__))
num = lambda s: int(s) if s.strip().isdigit() else 0
rows = {}
for f in sorted(glob.glob(os.path.join(H, "*-coaches.html"))):
    y = int(os.path.basename(f)[:4]); t = open(f, encoding="utf-8").read(); body = t[t.find("<tbody"):t.find("</tbody>")]
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S):
        c = dict(re.findall(r'data-stat="([^"]+)"[^>]*>(.*?)</t[dh]>', tr, re.S))
        if "coach" not in c: continue
        cid = re.search(r"/coaches/([^.]+)\.html", c["coach"]); sch = re.search(r"/schools/([^/]+)/", c.get("school", ""))
        if not cid or not sch: continue
        res = re.sub("<[^>]+>", "", c.get("ncaa_seas", "")).strip()
        rows.setdefault((y, sch.group(1)), []).append(dict(coach=cid.group(1), name=re.sub("<[^>]+>", "", c["coach"]), games=num(c.get("wins_seas", "")) + num(c.get("losses_seas", "")),
                                                          result=res, s16=int(("Regional" in res) or ("National" in res)), ncaa=int(bool(res)),
                                                          ncaa_car=num(re.sub("<[^>]+>", "", c.get("ncaa_car", ""))), s16_car=num(re.sub("<[^>]+>", "", c.get("sw16_car", "")))))
S16 = {}
for (y, s), lst in rows.items():
    for r in lst: S16[(r["coach"], y)] = max(S16.get((r["coach"], y), 0), r["s16"])
out = {}
for (y, s), lst in sorted(rows.items()):
    r = max(lst, key=lambda r: (bool(r["result"]), r["games"]))
    out.setdefault(str(y), {})[s] = dict(coach=r["coach"], name=r["name"], result=r["result"], ncaa_before=r["ncaa_car"] - r["ncaa"], s16_before=r["s16_car"] - r["s16"],
                                         s16_last5=sum(S16.get((r["coach"], yy), 0) for yy in range(y - 5, y)), coaches_this_season=len(lst))
json.dump(out, open(os.path.join(H, "coaches.json"), "w"), indent=0)
print({y: len(v) for y, v in out.items()})
print(out["2015"]["ucla"], out["2026"].get("duke"))
