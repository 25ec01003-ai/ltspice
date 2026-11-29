
import pandas as pd
import matplotlib.pyplot as plt

# All five CSV files
files = {
    "Toxe - Transfer (VDS = 1.1 V)": (
        "toxe -- Id_Vd at vg 1.1.csv", "V(vg)"
    ),
    "U0 - Output Characteristics": (
        "toxe -- Id_vdnew.csv", "V(vd)"
    ),
    "U0 - Transfer Characteristics": (
        "toxe -- Id_vg.csv", "V(vg)"
    ),
    "Vsat - Transfer Characteristics": (
        "VSAT -- Id_vg.csv", "V(vg)"
    ),
    "Vsat - Output Characteristics": (
        "VSAT-- Id_vdnew.csv", "V(vd)"
    )
}


# Function to read CSV data and separate parameter sweeps
def read_data(filename):

    rows = []
    sweep = "Sweep 1"

    with open(filename, "r", encoding="latin1") as f:

        header = f.readline().strip().split("\t")

        for line in f:
            line = line.strip()

            if not line:
                continue

            # Read the parameter value for each sweep
            if "Step Information:" in line:
                sweep = line.split("Step Information:", 1)[1].strip()
                continue

            values = line.split("\t")

            if len(values) != len(header):
                continue

            row = dict(zip(header, values))

            try:
                row["V(vd)"] = float(row["V(vd)"])
                row["V(vg)"] = float(row["V(vg)"])
                row["Id(M1)"] = float(row["Id(M1)"])
                row["Sweep"] = sweep

                rows.append(row)

            except (ValueError, KeyError):
                continue

    return pd.DataFrame(rows)


# Plot all datasets
for title, (filename, x_axis) in files.items():

    df = read_data(filename)

    if df.empty:
        print("No valid data found in:", filename)
        continue

    plt.figure(figsize=(8, 5))

    # Plot each parameter sweep separately
    for label, group in df.groupby("Sweep", sort=False):

        plt.plot(
            group[x_axis],
            group["Id(M1)"] * 1000,
            label=label
        )

    if x_axis == "V(vd)":
        plt.xlabel("Drain Voltage VDS (V)")
    else:
        plt.xlabel("Gate Voltage VGS (V)")

    plt.ylabel("Drain Current ID (mA)")
    plt.title(title)

    plt.grid(True)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.show()
