import csv
import matplotlib.pyplot as plt

data = {64: [], 128: []}
with open("results/e4.csv") as f:
    for row in csv.DictReader(f):
        data[int(row["N"])].append({
            "cores": int(row["cores"]),
            "speedup": float(row["speedup"]),
            "eficiencia": float(row["eficiencia"]) * 100,
            "l2_misses": int(row["l2_misses"]),
        })

cores = [1, 2, 4, 8]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))

# Speedup vs Ideal
ax1.plot(cores, cores, "k--", label="Ideal")
for N, style in [(64, "o-"), (128, "s-")]:
    ax1.plot([r["cores"] for r in data[N]], [r["speedup"] for r in data[N]], style, label=f"N = {N}")
ax1.set_title("E4: Speedup (O3CPU, ancho = 2)")
ax1.set_xlabel("Núcleos")
ax1.set_ylabel("Speedup")
ax1.set_xticks(cores)
ax1.grid(True, alpha=0.3)
ax1.legend()

# Eficiencia
for N, style in [(64, "o-"), (128, "s-")]:
    ax2.plot([r["cores"] for r in data[N]], [r["eficiencia"] for r in data[N]], style, label=f"N = {N}")
ax2.set_title("E4: Eficiencia paralela")
ax2.set_xlabel("Núcleos")
ax2.set_ylabel("Eficiencia (%)")
ax2.set_xticks(cores)
ax2.set_ylim(80, 102)
ax2.grid(True, alpha=0.3)
ax2.legend()

plt.tight_layout()
plt.savefig("results/e4_escalamiento.png", dpi=200)
print("Gráfico guardado en results/e4_escalamiento.png")
