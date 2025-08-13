# applXTZ Token Analysis - Setup and Usage Guide

## Installation Requirements

Create a new Python environment and install the required packages:

```bash
pip install web3 pandas matplotlib seaborn numpy requests
```

## Setup Instructions

1. **Get the Contract Address**: Replace `0xcFD2f5FAF6D92D963238E74321325A90BA67fCA3` in the script with the actual applXTZ contract address.

1.1 **Add RPC URL**: Replace `RPC_URL` in the data_collector.py script with the actual RPC. 

2. **Run the Analysis**:
   ```bash
   python applxtz_analyzer.py
   ```

## What the Script Analyzes

### Key Metrics Tracked:
- **Token Issuance**: How many applXTZ tokens are minted over time
- **Early Withdrawals**: Users claiming the 20% immediately via `withdrawToByLockTimestamp`
- **Vesting Behavior**: Users waiting for the full 180-day vesting period
- **User Retention**: How many users hold vs withdraw their tokens
- **Withdrawal Patterns**: Time distribution of when users withdraw

### Specific Behaviors Identified:

1. **Immediate Claimers** (≤1 day): Users who claim the 20% as soon as they receive tokens
2. **Early Withdrawers** (1-180 days): Users who withdraw before full vesting
3. **Patient Investors** (≥180 days): Users who wait for full vesting
4. **Active Holders**: Users who still have locked tokens

### Output Files Generated:

1. **applxtz_analysis.png**: Comprehensive dashboard with 12 different charts
2. **applxtz_analysis_report.txt**: Detailed text report with insights
3. **applxtz_locks.csv**: All lock creation events
4. **applxtz_removals.csv**: All lock removal events  
5. **applxtz_transfers.csv**: All token transfers (mints/burns)
6. **applxtz_withdrawals.csv**: Detailed withdrawal analysis

### Dashboard Visualizations:

1. **Daily Token Issuance**: Tracks minting activity over time
2. **Daily Token Withdrawals**: Shows burning/withdrawal patterns
3. **Cumulative Users**: User adoption growth
4. **Time Until Withdrawal**: Distribution of how long users wait
5. **Early vs Full Vesting**: Pie chart of withdrawal strategies
6. **Withdrawal Amount Distribution**: Histogram of withdrawal sizes
7. **Monthly Activity**: Lock creation trends by month
8. **User Retention**: Still holding vs withdrawn
9. **Transaction Volume**: Daily transaction counts
10. **Token Supply**: Cumulative supply changes
11. **Amount vs Time Held**: Scatter plot analysis
12. **Weekly Cohorts**: New user acquisition by week

## Key Questions Answered:

✅ **Are users claiming 20% instantly?**
- Immediate withdrawal rate metric
- Time distribution charts
- Early withdrawal behavior analysis

✅ **Are users waiting for vesting?**
- Patient investor identification
- Full vesting completion rates
- Retention analysis

✅ **User behavior patterns:**
- Withdrawal timing preferences
- Amount vs patience correlation
- Cohort behavior differences

✅ **Token economics:**
- Velocity and circulation
- Supply/demand dynamics
- User growth trends

## Understanding the Vesting Schedule:

The contract implements a specific unlock schedule:
- **Day 1**: 20% immediately unlocked
- **Days 2-180**: Linear unlock of remaining 80%
- **Day 180+**: 100% unlocked

The script calculates exactly how much each user can withdraw at any given time and tracks their actual behavior against these theoretical maximums.

## Contract Events Monitored:

- **LockCreated**: When tokens enter vesting (user receives applXTZ)
- **LockRemoved**: When tokens are withdrawn
- **Transfer**: All token movements (mint/burn/transfer)
- **Transaction Analysis**: Method calls to identify early withdrawals

## Customization Options:

You can modify the script to:
- Add specific user analysis
- Change time windows for analysis
- Add new behavioral categories
- Export data in different formats
- Create custom visualizations

## Troubleshooting:

If you encounter issues:
1. Ensure the contract address is correct
2. Check your internet connection for RPC access
3. Verify all Python packages are installed
4. Consider rate limiting if making many requests

The script is designed to be robust and will continue working even if some data is missing or if there are network issues.
