import csv, glob, re

rows = []
for p in sorted(glob.glob("results/e4/N*/stats.txt")):
    m = re.match(r"N(\d+)_n(\d+)", p.split("/")[-2])
    N, cores = int(m.group(1)), int(m.group(2))
    roi = open(p).read().split("End Simulation Statistics")[0]
    ticks = int(re.search(r"simTicks\s+(\d+)", roi).group(1))
    secs  = float(re.search(r"simSeconds\s+([\d.eE+-]+)", roi).group(1))
    l2m   = sum(map(int, re.findall(r"l2caches?\.overallMisses::total\s+(\d+)", roi)))
    rows.append({"N": N, "cores": cores, "simTicks": ticks, "simSeconds": secs, "l2_misses": l2m})

base = {r["N"]: r["simTicks"] for r in rows if r["cores"] == 1}
for r in rows:
    s = base[r["N"]] / r["simTicks"]
    e = s / r["cores"]
    f = ((r["cores"] / s) - 1) / (r["cores"] - 1) if r["cores"] > 1 else 0.0
    r["speedup"] = round(s, 4)
    r["eficiencia"] = round(e, 4)
    r["fraccion_serial"] = round(f, 5)

rows.sort(key=lambda x: (x["N"], x["cores"]))
with open("results/e4.csv", "w", newline="") as out:
    w = csv.DictWriter(out, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print("CSV regenerado: results/e4.csv")
