import pandas as pd
import matplotlib.pyplot as plt

# Lint datasets
files = {
    "Lint - Output": ("Lint -- Id_vd.csv.csv", "V(vd)"),
    "Lint - Transfer": ("Lint -- Id_vg.csv", "V(vg)")
}


def read_sweep_file(filename):
    records = []
    current_step = "Sweep 1"

    with open(filename, "r", encoding="latin1") as f:
        header = f.readline().strip().split("\t")

        for line in f:
            line = line.strip()

            if not line:
                continue

            if "Step Information:" in line:
                current_step = line.split("Step Information:", 1)[1].strip()
                continue

            values = line.split("\t")

            if len(values) != len(header):
                continue

            try:
                row = dict(zip(header, values))

                float(row["V(vd)"])
                float(row["V(vg)"])
                float(row["Id(M1)"])

                row["Sweep"] = current_step
                records.append(row)

            except (ValueError, KeyError):
                continue

    df = pd.DataFrame(records)

    for col in ["V(vd)", "V(vg)", "Id(M1)"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df.dropna(subset=["V(vd)", "V(vg)", "Id(M1)"])


# Generate separate graphs for each Lint dataset
for title, (filename, xcol) in files.items():

    df = read_sweep_file(filename)

    if df.empty:
        print(f"No valid data found in {filename}")
        continue

    plt.figure(figsize=(8, 5))

    for label, group in df.groupby("Sweep", sort=False):
        plt.plot(
            group[xcol],
            group["Id(M1)"] * 1000,
            label=label
        )

    xlabel = "VDS (V)" if xcol == "V(vd)" else "VGS (V)"

    plt.xlabel(xlabel)
    plt.ylabel("Drain Current ID (mA)")
    plt.title(title + " Characteristics")
    plt.grid(True)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.show()