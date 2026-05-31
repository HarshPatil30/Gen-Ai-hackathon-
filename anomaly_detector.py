import pandas as pd
import numpy as np

def detect_anomalies(df):
    """
    Detect anomalies in surveillance data using baseline statistics.
    
    Process each district separately.
    For each syndrome:
    - Compute baseline mean and std using weeks <= (max_week - 3) only
    - Flag anomaly if current value > baseline_mean + 1.5*baseline_std
    - Compute outbreak probability = min(1.0, (current - mean) / (3*std))
    - Clamp probability to 0.0 if negative
    """
    
    syndromes = ['ILI_cases', 'Diarrhoea_cases', 'Fever_cases', 'Rash_cases']
    
    # Create a copy to avoid modifying the input
    result_df = df.copy()
    
    # Initialize new columns
    for syndrome in syndromes:
        prefix = syndrome.split('_')[0]
        result_df[f'{prefix}_flagged'] = False
        result_df[f'{prefix}_prob'] = 0.0
    
    print("=" * 80)
    print("ANOMALY DETECTION ANALYSIS (Baseline-based detection)")
    print("=" * 80)
    
    max_week = df['Week'].max()
    baseline_cutoff = max_week - 3  # Weeks 1-13 for baseline
    
    # Process each district separately
    for district in sorted(result_df['District'].unique()):
        # Filter by district and sort by week
        district_mask = result_df['District'] == district
        district_indices = result_df[district_mask].index
        district_df = result_df.loc[district_mask].sort_values('Week').reset_index(drop=True)
        
        print(f"\n{district}:")
        print("-" * 80)
        
        for syndrome in syndromes:
            # Get all values for this syndrome in this district
            syndrome_series = district_df[syndrome].values
            weeks = district_df['Week'].values
            
            # Compute baseline stats using only weeks <= baseline_cutoff
            baseline_mask = weeks <= baseline_cutoff
            baseline_values = syndrome_series[baseline_mask]
            
            baseline_mean = np.mean(baseline_values)
            baseline_std = np.std(baseline_values)
            threshold = baseline_mean + 1.5 * baseline_std
            
            # Print debug info for Visakhapatanam Diarrhoea_cases
            if district == "Visakhapatanam" and syndrome == "Diarrhoea_cases":
                print(f"\n{syndrome} (DEBUG):")
                print(f"  Baseline period: weeks 1-{baseline_cutoff}")
                print(f"  Baseline mean: {baseline_mean:.2f}")
                print(f"  Baseline std: {baseline_std:.2f}")
                print(f"  Threshold (mean + 1.5*std): {threshold:.2f}")
            
            # Apply anomaly detection to ALL weeks using baseline stats
            for position in range(len(district_df)):
                original_idx = district_indices[position]
                week = weeks[position]
                current_value = syndrome_series[position]
                
                # Flag if current > baseline_mean + 1.5*baseline_std
                is_flagged = current_value > threshold
                
                # Compute outbreak probability
                if baseline_std > 0:
                    prob = (current_value - baseline_mean) / (3 * baseline_std)
                    prob = min(1.0, max(0.0, prob))  # Clamp to [0, 1]
                else:
                    prob = 0.0 if current_value <= baseline_mean else 1.0
                
                # Print debug for weeks 15-16 of Visakhapatanam Diarrhoea
                if district == "Visakhapatanam" and syndrome == "Diarrhoea_cases" and week >= 15:
                    zscore = (current_value - baseline_mean) / baseline_std if baseline_std > 0 else 0
                    print(f"  Week {week}: Value={current_value}, Z-score={zscore:.2f}, Flagged={is_flagged}, Prob={prob:.2f}")
                
                # Update result dataframe
                prefix = syndrome.split('_')[0]
                result_df.loc[original_idx, f'{prefix}_flagged'] = is_flagged
                result_df.loc[original_idx, f'{prefix}_prob'] = prob
    
    print("\n" + "=" * 80)
    
    # Save results
    result_df.to_csv('anomaly_results.csv', index=False)
    
    # Print flagged rows
    flagged_cols = [col for col in result_df.columns if col.endswith('_flagged')]
    flagged_rows = result_df[result_df[flagged_cols].any(axis=1)]
    
    print("\nFLAGGED ANOMALIES")
    print("=" * 80)
    if len(flagged_rows) > 0:
        print(flagged_rows.to_string(index=False))
        print(f"\nTotal flagged rows: {len(flagged_rows)}")
    else:
        print("No anomalies detected.")
    print("=" * 80)
    
    return result_df

if __name__ == "__main__":
    # Load the surveillance data
    df = pd.read_csv('surveillance_ready.csv')
    
    # Detect anomalies
    results = detect_anomalies(df)
    
    print(f"\nProcessing complete. Results saved to anomaly_results.csv")
