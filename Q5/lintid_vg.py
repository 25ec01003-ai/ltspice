
import pandas as pd
import matplotlib.pyplot as plt

file = "lint -- Id_vg.csv.csv"

with open(file, encoding="latin1") as f:
    lines = f.readlines()

steps = [
    line.strip().split("Step Information: ")[1]
    for line in lines if "Step Information:" in line
]

df = pd.read_csv(file, sep="\t", encoding="latin1")
df = df[pd.to_numeric(df["V(vg)"], errors="coerce").notna()].copy()

for col in ["V(vd)", "V(vg)", "Id(M1)"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["V(vd)", "V(vg)", "Id(M1)"])
n = len(df) // 3

for i in range(3):
    g = df.iloc[i*n:(i+1)*n]
    plt.plot(g["V(vg)"], g["Id(M1)"]*1000, label=steps[i])

plt.xlabel("VGS (V)")
plt.ylabel("ID (mA)")
plt.title("Transfer Characteristics - Lint")
plt.grid(True)
plt.legend(title="Ndep sweep")
plt.tight_layout()
plt.show()
