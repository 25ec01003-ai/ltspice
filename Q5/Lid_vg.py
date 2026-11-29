
import pandas as pd
import matplotlib.pyplot as plt

# Read the transfer-characteristics dataset
df = pd.read_csv("L -- Id_vg.csv", sep="\t", encoding="latin1")

# Convert columns to numeric values
df["V(vd)"] = pd.to_numeric(df["V(vd)"], errors="coerce")
df["V(vg)"] = pd.to_numeric(df["V(vg)"], errors="coerce")
df["Id(M1)"] = pd.to_numeric(df["Id(M1)"], errors="coerce")

# Remove step-information rows
raw = pd.read_csv("L -- Id_vg.csv", sep="\t", encoding="latin1")
step = raw["Vg"].astype(str).str.contains("Step Information", na=False)
df["width"] = step.cumsum()
df = df.dropna(subset=["V(vd)", "V(vg)", "Id(M1)"])

# Plot ID versus VGS for each sweep
for width, group in df.groupby("width"):
    plt.plot(group["V(vg)"], group["Id(M1)"] * 1e3,
             label=f"Sweep {int(width)}")

plt.xlabel("Gate voltage VGS (V)")
plt.ylabel("Drain current ID (mA)")
plt.title("MOSFET Transfer Characteristics")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
