
import os
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# 1. FILE NAMES
# Keep all CSV files in the current working directory.
# =====================================================

FILES = {
    "L_Id_Vd": "L -- Id_vd.csv",
    "L_Id_Vg": "L -- Id_vg.csv",
    "Lint_Id_Vd": "Lint -- Id_vd.csv.csv",
    "Lint_Id_Vg": "Lint -- Id_vg.csv",
    "ndep_Id_Vd": "ndep -- Id_vd.csv.csv",
    "ndep_Id_Vg": "ndep -- Id_vg.csv.csv",
}


# =====================================================
# 2. READ EACH CSV FILE
# Supports tab-separated and comma-separated data.
# =====================================================

def load_data(filename):
    if not os.path.isfile(filename):
        print(f"File not found: {filename}")
        return {}

    with open(filename, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    if not lines:
        return {}

    delimiter = "\t" if "\t" in lines[0] else ","
    columns = [
        c.strip().strip('"')
        for c in lines[0].strip().split(delimiter)
    ]

    result = {}
    step_name = "Step 1"
    rows = []

    def save_step():
        if rows:
            df = pd.DataFrame(rows, columns=columns)

            for col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

            df.dropna(how="all", inplace=True)

            if not df.empty:
                result[step_name] = df.copy()

    for line in lines[1:]:
        line = line.strip()

        if not line:
            continue

        if "Step Information:" in line:
            save_step()
            rows.clear()

            match = re.search(
                r"Step Information:\s*(.*?)\s*\(Step:\s*(\d+)/(\d+)\)",
                line
            )

            if match:
                step_name = (
                    f"{match.group(1)} "
                    f"(Step {match.group(2)}/{match.group(3)})"
                )
            else:
                step_name = f"Step {len(result) + 1}"

            continue

        values = [
            v.strip().strip('"')
            for v in line.split(delimiter)
        ]

        if len(values) != len(columns):
            continue

        try:
            rows.append([float(v) for v in values])
        except ValueError:
            continue

    save_step()
    return result


# =====================================================
# 3. IDENTIFY VOLTAGE AND CURRENT COLUMNS
# =====================================================

def extract_xy(df, curve_type):
    columns = list(df.columns)

    def find_column(candidates):
        for col in columns:
            if str(col).strip().lower() in candidates:
                return col

        for col in columns:
            name = str(col).strip().lower()
            if any(c in name for c in candidates):
                return col

        return None

    if curve_type == "Id-Vd":
        xcol = find_column(["vd", "v(vd)", "vds"])
    else:
        xcol = find_column(["vg", "v(vg)", "vgs"])

    ycol = find_column(["id", "id(m1)", "i(d)", "drain current"])

    if xcol is None:
        xcol = columns[0]

    if ycol is None:
        ycol = columns[-1]

    x = pd.to_numeric(df[xcol], errors="coerce").to_numpy()
    y = pd.to_numeric(df[ycol], errors="coerce").to_numpy()

    valid = np.isfinite(x) & np.isfinite(y)

    return x[valid], y[valid] * 1000  # Convert A to mA


# =====================================================
# 4. PLOT EACH FILE SEPARATELY
# No combined comparison graphs.
# =====================================================

def plot_file(filename, title, curve_type):
    data = load_data(filename)

    if not data:
        print(f"Skipping {filename}: no readable data.")
        return

    fig, ax = plt.subplots(figsize=(8, 5))

    for step, df in data.items():
        x, y = extract_xy(df, curve_type)

        if len(x):
            ax.plot(x, y, linewidth=2, label=step)

    if curve_type == "Id-Vd":
        ax.set_xlabel("Drain Voltage Vd (V)")
    else:
        ax.set_xlabel("Gate Voltage Vg (V)")

    ax.set_ylabel("Drain Current Id (mA)")
    ax.set_title(title)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(fontsize=8)

    plt.tight_layout()
    plt.show()


# =====================================================
# 5. INDIVIDUAL L PLOTS
# =====================================================

plot_file(
    "L -- Id_vd.csv",
    "L: Drain Current vs Drain Voltage",
    "Id-Vd"
)

plot_file(
    "L -- Id_vg.csv",
    "L: Drain Current vs Gate Voltage",
    "Id-Vg"
)


# =====================================================
# 6. INDIVIDUAL Lint PLOTS
# =====================================================

plot_file(
    "Lint -- Id_vd.csv.csv",
    "Lint: Drain Current vs Drain Voltage",
    "Id-Vd"
)

plot_file(
    "Lint -- Id_vg.csv",
    "Lint: Drain Current vs Gate Voltage",
    "Id-Vg"
)


# =====================================================
# 7. INDIVIDUAL ndep PLOTS
# =====================================================

plot_file(
    "ndep -- Id_vd.csv.csv",
    "ndep: Drain Current vs Drain Voltage",
    "Id-Vd"
)

plot_file(
    "ndep -- Id_vg.csv.csv",
    "ndep: Drain Current vs Gate Voltage",
    "Id-Vg"
)


print("All individual plots displayed. No combined graphs created.")
