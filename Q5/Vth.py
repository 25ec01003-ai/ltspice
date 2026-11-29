import os
import pandas as pd
import matplotlib.pyplot as plt

def read_file_with_fallback(filename):
    """Attempt reading with common encodings to avoid UnicodeDecodeError."""
    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin1", "utf-16", "utf-16-le"]
    for enc in encodings:
        try:
            with open(filename, "r", encoding=enc) as f:
                return f.readlines()
        except (UnicodeDecodeError, UnicodeError):
            continue
    with open(filename, "r", encoding="utf-8", errors="replace") as f:
        return f.readlines()

def plot_simulation(filename, x_label, y_label, title, output_name):
    if not os.path.exists(filename):
        print(f"File not found: {filename}")
        return

    lines = read_file_with_fallback(filename)
    if not lines:
        print(f"File is empty or unreadable: {filename}")
        return

    # Extract column headers
    columns = lines[0].strip().split("\t")
    sweeps = []
    current_label = "Sweep 1"
    current_data = []

    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue

        # Detect parameter-sweep information
        if "Step Information:" in line:
            if current_data:
                sweeps.append((current_label, current_data))
                current_data = []
            current_label = line.replace("Step Information:", "").strip()
            continue

        values = line.split("\t")
        try:
            numbers = [float(v) for v in values]
            if len(numbers) == len(columns):
                current_data.append(numbers)
        except ValueError:
            continue

    if current_data:
        sweeps.append((current_label, current_data))

    if not sweeps:
        print(f"No numeric data found in {filename}")
        return

    # Plot matching the reference figure style (800x500 px)
    plt.figure(figsize=(8, 5), dpi=100)

    for label, data in sweeps:
        df = pd.DataFrame(data, columns=columns)
        x = df.iloc[:, 0]
        # Convert Drain Current from Amperes (A) to Milliamperes (mA)
        y = df.iloc[:, -1] * 1e3

        plt.plot(x, y, linewidth=1.5, label=label)

    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True)
    plt.legend(loc="upper left", fontsize=8)
    plt.tight_layout()

    plt.savefig(output_name, dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    print(f"Saved plot: {output_name}")


# ============================================================
# RUN PLOT FOR TOXE: ID vs VD (VGS = 1.1 V)
# ============================================================
plot_simulation(
    filename="toxe -- Id_Vd at vg 1.1.csv",
    x_label="Drain Voltage VDS (V)",
    y_label="Drain Current ID (mA)",
    title="Toxe - Output (VGS = 1.1 V)",
    output_name="toxe_Id_Vd_vg1.1.png"
)