import pandas as pd


def parse_ltspice_raw(filepath):
    """Parses stepped LTspice DC sweep data into a clean pandas DataFrame."""
    records = []
    step_label = None

    with open(filepath, 'r', encoding='latin1') as f:
        # Read header columns
        header = f.readline().strip().split('\t')

        for line in f:
            line = line.strip()
            if not line:
                continue
            # Check for LTspice step annotation lines
            if line.startswith('Step Information:'):
                step_label = line.split(':')[1].split('(')[0].strip()
            else:
                values = [float(x) for x in line.split('\t')]
                records.append([step_label] + values)

    df = pd.DataFrame(records, columns=['Step'] + header)
    return df


# Load both datasets
df_vd = parse_ltspice_raw('W1 -- Id_vd.csv')
df_vg = parse_ltspice_raw('W1 -- Id_vg.csv')

# Export to clean CSVs (standard comma-separated format)
df_vd.to_csv('cleaned_Id_vs_Vd.csv', index=False)
df_vg.to_csv('cleaned_Id_vs_Vg.csv', index=False)

# Optional: Pivot to wide format (Columns: Vd, W=500n, W=1µ, W=2µ)
df_vd_wide = df_vd.pivot(index='Vd', columns='Step', values='Id(M1)')
print('--- Output Characteristics Table (First 5 rows) ---')
print(df_vd_wide.head())