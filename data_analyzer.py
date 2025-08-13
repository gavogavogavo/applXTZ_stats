#!/usr/bin/env python3
"""
Script 2: Data Analyzer
Reads CSV data and generates comprehensive analysis report
"""

import pandas as pd
import glob
import os
from datetime import datetime

class DataAnalyzer:
    def __init__(self):
        self.locks_df = None
        self.removals_df = None
        self.load_data()
    
    def load_data(self):
        """Load the most recent CSV files"""
        print("📊 Loading data...")
        
        # Find the most recent complete files (not partial)
        locks_files = glob.glob('locks_created.csv')
        removals_files = glob.glob('locks_removed.csv')
        
        # If no complete files, look for partial files
        if not locks_files:
            locks_files = glob.glob('locks_created_partial_*.csv')
        if not removals_files:
            removals_files = glob.glob('locks_removed_partial_*.csv')
        
        # Load locks data
        if locks_files:
            latest_locks = max(locks_files, key=os.path.getctime)
            self.locks_df = pd.read_csv(latest_locks)
            print(f"✅ Loaded {len(self.locks_df)} LockCreated events from {latest_locks}")
        else:
            self.locks_df = pd.DataFrame()
            print("⚠️  No LockCreated data found")
        
        # Load removals data
        if removals_files:
            latest_removals = max(removals_files, key=os.path.getctime)
            self.removals_df = pd.read_csv(latest_removals)
            print(f"✅ Loaded {len(self.removals_df)} LockRemoved events from {latest_removals}")
        else:
            self.removals_df = pd.DataFrame()
            print("⚠️  No LockRemoved data found")
    
    def analyze_current_state(self):
        """Analyze current vesting state"""
        print("\n" + "="*60)
        print("CURRENT VESTING STATE ANALYSIS")
        print("="*60)
        
        if self.locks_df.empty:
            print("❌ No lock data available")
            return
        
        # Convert timestamp columns
        if 'timestamp' in self.locks_df.columns:
            self.locks_df['timestamp'] = pd.to_datetime(self.locks_df['timestamp'])
        if 'lock_date' in self.locks_df.columns:
            self.locks_df['lock_date'] = pd.to_datetime(self.locks_df['lock_date'])
        # Deduplicate by account+lock_timestamp to avoid double counting
        locks = self.locks_df.drop_duplicates(subset=['account', 'lock_timestamp'], keep='last')
        # Active locks (still have funds)
        active_locks = locks[locks['is_active'] == True]
        
        print(f"📈 Total vesting schedules created: {len(locks):,}")
        print(f"🔒 Currently active vesting schedules: {len(active_locks):,}")
        tvl_now = active_locks.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
        print(f"💰 Total XTZ currently locked: {tvl_now:.2f} XTZ")
        print(f"📊 Average XTZ per active lock: {active_locks['current_amount_xtz'].mean():.2f} XTZ")
        if 'withdrawable_now_xtz' in active_locks.columns:
            withdrawable_now = active_locks['withdrawable_now_xtz'].fillna(0).sum()
            pct_withdrawable = (withdrawable_now / tvl_now * 100.0) if tvl_now > 0 else 0.0
            print(f"💧 Withdrawable now (sum): {withdrawable_now:.2f} XTZ ({pct_withdrawable:.1f}% of TVL)")
        if 'remainder_loss_now_xtz' in active_locks.columns:
            remainder_now = active_locks['remainder_loss_now_xtz'].fillna(0).sum()
            pct_remainder = (remainder_now / tvl_now * 100.0) if tvl_now > 0 else 0.0
            print(f"🔥 Potential immediate burn (sum): {remainder_now:.2f} XTZ ({pct_remainder:.1f}% of TVL)")

        # Central tendency to understand typical lock size
        if not active_locks.empty:
            median_amt = active_locks['current_amount_xtz'].median()
            p90_amt = active_locks['current_amount_xtz'].quantile(0.9)
            print(f"📐 Median active lock: {median_amt:.2f} XTZ (p90: {p90_amt:.2f} XTZ)")
            # Top 5 largest active locks (address truncated)
            top5 = active_locks.nlargest(5, 'current_amount_xtz')[['account', 'current_amount_xtz']]
            if not top5.empty:
                print("🏆 Top 5 active locks by size:")
                for _, r in top5.iterrows():
                    print(f"   {str(r['account'])[:10]}…  {r['current_amount_xtz']:.2f} XTZ")
        # Liquidity now metrics (optional columns)
        if 'withdrawable_now_xtz' in active_locks.columns:
            withdrawable_now = active_locks['withdrawable_now_xtz'].fillna(0).sum()
            print(f"💧 Withdrawable now (sum): {withdrawable_now:.2f} XTZ")
        if 'remainder_loss_now_xtz' in active_locks.columns:
            remainder_now = active_locks['remainder_loss_now_xtz'].fillna(0).sum()
            print(f"🔥 Potential immediate burn (sum): {remainder_now:.2f} XTZ")
        
        # Lock distribution
        if not active_locks.empty:
            print(f"\n📊 Active Lock Distribution:")
            print(f"   Small locks (< 10 XTZ): {len(active_locks[active_locks['current_amount_xtz'] < 10]):,}")
            print(f"   Medium locks (10-100 XTZ): {len(active_locks[(active_locks['current_amount_xtz'] >= 10) & (active_locks['current_amount_xtz'] < 100)]):,}")
            print(f"   Large locks (100+ XTZ): {len(active_locks[active_locks['current_amount_xtz'] >= 100]):,}")
    
    def analyze_early_withdrawals(self):
        """Analyze early withdrawal behavior"""
        print("\n" + "="*60)
        print("EARLY WITHDRAWAL ANALYSIS")
        print("="*60)
        
        if self.removals_df.empty:
            print("❌ No removal data available")
            return
        
        # Convert timestamp columns
        if 'timestamp' in self.removals_df.columns:
            self.removals_df['timestamp'] = pd.to_datetime(self.removals_df['timestamp'])
        if 'lock_date' in self.removals_df.columns:
            self.removals_df['lock_date'] = pd.to_datetime(self.removals_df['lock_date'])
        
        # Calculate vesting duration for each removal
        self.removals_df['vesting_duration_days'] = (
            self.removals_df['timestamp'] - self.removals_df['lock_date']
        ).dt.days
        
        print(f"📊 Total early withdrawals: {len(self.removals_df):,}")
        print(f"👥 Unique users who withdrew early: {self.removals_df['account'].nunique():,}")
        print(f"💰 Total XTZ claimed early: {self.removals_df['claimed_amount_xtz'].sum():.2f} XTZ")
        print(f"🏦 Total XTZ forfeited: {self.removals_df['forfeited_amount_xtz'].sum():.2f} XTZ")
        print(f"📈 Average claim amount: {self.removals_df['claimed_amount_xtz'].mean():.2f} XTZ")
        print(f"📊 Average forfeited amount: {self.removals_df['forfeited_amount_xtz'].mean():.2f} XTZ")
        
        # Claim efficiency analysis
        print(f"\n🎯 Claim Efficiency Analysis:")
        print(f"   Average claim efficiency: {self.removals_df['claim_efficiency'].mean():.1f}%")
        print(f"   Median claim efficiency: {self.removals_df['claim_efficiency'].median():.1f}%")
        
        # Efficiency distribution
        high_efficiency = self.removals_df[self.removals_df['claim_efficiency'] >= 80]
        medium_efficiency = self.removals_df[(self.removals_df['claim_efficiency'] >= 40) & (self.removals_df['claim_efficiency'] < 80)]
        low_efficiency = self.removals_df[self.removals_df['claim_efficiency'] < 40]
        
        print(f"   High efficiency claims (80%+): {len(high_efficiency):,} ({len(high_efficiency)/len(self.removals_df)*100:.1f}%)")
        print(f"   Medium efficiency claims (40-80%): {len(medium_efficiency):,} ({len(medium_efficiency)/len(self.removals_df)*100:.1f}%)")
        print(f"   Low efficiency claims (<40%): {len(low_efficiency):,} ({len(low_efficiency)/len(self.removals_df)*100:.1f}%)")

        # Largest economic impacts
        top_forfeit = self.removals_df.nlargest(5, 'forfeited_amount_xtz')[['account','forfeited_amount_xtz']]
        if not top_forfeit.empty:
            print("\n💥 Biggest forfeits (top 5):")
            for _, r in top_forfeit.iterrows():
                print(f"   {str(r['account'])[:10]}…  {r['forfeited_amount_xtz']:.2f} XTZ")
        top_claims = self.removals_df.nlargest(5, 'claimed_amount_xtz')[['account','claimed_amount_xtz']]
        if not top_claims.empty:
            print("\n💸 Biggest claims (top 5):")
            for _, r in top_claims.iterrows():
                print(f"   {str(r['account'])[:10]}…  {r['claimed_amount_xtz']:.2f} XTZ")
    
    def analyze_timing_patterns(self):
        """Analyze when users typically claim"""
        print("\n" + "="*60)
        print("TIMING PATTERN ANALYSIS")
        print("="*60)
        
        if self.removals_df.empty:
            print("❌ No removal data available")
            return
        
        # Ensure vesting duration exists
        if 'vesting_duration_days' not in self.removals_df.columns:
            if 'timestamp' in self.removals_df.columns and 'lock_date' in self.removals_df.columns:
                self.removals_df['timestamp'] = pd.to_datetime(self.removals_df['timestamp'])
                self.removals_df['lock_date'] = pd.to_datetime(self.removals_df['lock_date'])
                self.removals_df['vesting_duration_days'] = (
                    self.removals_df['timestamp'] - self.removals_df['lock_date']
                ).dt.days
            else:
                print("⚠️  Missing timestamps to compute vesting durations")
                return
        # Vesting duration analysis
        print(f"⏰ Vesting Duration Analysis:")
        print(f"   Average vesting duration: {self.removals_df['vesting_duration_days'].mean():.1f} days")
        print(f"   Median vesting duration: {self.removals_df['vesting_duration_days'].median():.1f} days")
        print(f"   Shortest vesting: {self.removals_df['vesting_duration_days'].min():.1f} days")
        print(f"   Longest vesting: {self.removals_df['vesting_duration_days'].max():.1f} days")
        
        # Timing distribution
        immediate_claims = self.removals_df[self.removals_df['vesting_duration_days'] <= 1]
        early_claims = self.removals_df[(self.removals_df['vesting_duration_days'] > 1) & (self.removals_df['vesting_duration_days'] <= 30)]
        mid_claims = self.removals_df[(self.removals_df['vesting_duration_days'] > 30) & (self.removals_df['vesting_duration_days'] <= 90)]
        late_claims = self.removals_df[self.removals_df['vesting_duration_days'] > 90]
        
        print(f"\n📅 Claim Timing Distribution:")
        print(f"   Immediate claims (≤1 day): {len(immediate_claims):,} ({len(immediate_claims)/len(self.removals_df)*100:.1f}%)")
        print(f"   Early claims (2-30 days): {len(early_claims):,} ({len(early_claims)/len(self.removals_df)*100:.1f}%)")
        print(f"   Mid-term claims (31-90 days): {len(mid_claims):,} ({len(mid_claims)/len(self.removals_df)*100:.1f}%)")
        print(f"   Late claims (>90 days): {len(late_claims):,} ({len(late_claims)/len(self.removals_df)*100:.1f}%)")
    
    def analyze_economic_impact(self):
        """Analyze economic impact and protocol revenue"""
        print("\n" + "="*60)
        print("ECONOMIC IMPACT ANALYSIS")
        print("="*60)
        
        if self.removals_df.empty:
            print("❌ No removal data available")
            return
        
        total_claimed = self.removals_df['claimed_amount_xtz'].sum()
        total_forfeited = self.removals_df['forfeited_amount_xtz'].sum()
        total_original = self.removals_df['original_amount_xtz'].sum()
        
        print(f"💰 Economic Summary:")
        print(f"   Total original value locked: {total_original:.2f} XTZ")
        print(f"   Total value claimed by users: {total_claimed:.2f} XTZ")
        print(f"   Total value forfeited to protocol: {total_forfeited:.2f} XTZ")
        print(f"   Protocol revenue from forfeitures: {total_forfeited:.2f} XTZ")
        print(f"   User retention rate: {(total_claimed/total_original)*100:.1f}%")
        print(f"   Protocol retention rate: {(total_forfeited/total_original)*100:.1f}%")
        
        # Value per claim analysis
        print(f"\n📊 Value Analysis per Claim:")
        print(f"   Average original lock size: {self.removals_df['original_amount_xtz'].mean():.2f} XTZ")
        print(f"   Average claim amount: {self.removals_df['claimed_amount_xtz'].mean():.2f} XTZ")
        print(f"   Average forfeited amount: {self.removals_df['forfeited_amount_xtz'].mean():.2f} XTZ")
        print(f"   Value forfeited per early withdrawal: {total_forfeited/len(self.removals_df):.2f} XTZ")
        if total_original > 0:
            print(f"   Forfeiture rate vs original: {(total_forfeited/total_original)*100:.1f}%")
    
    def generate_summary_report(self):
        """Generate comprehensive summary report"""
        print("\n" + "="*60)
        print("COMPREHENSIVE SUMMARY REPORT")
        print("="*60)
        
        # Current state (dedup locks)
        if not self.locks_df.empty:
            locks = self.locks_df.drop_duplicates(subset=['account', 'lock_timestamp'], keep='last')
            locks_active_df = locks[locks['is_active'] == True]
            active_locks = len(locks_active_df)
            current_tvl = locks_active_df.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
            withdrawable_now = locks_active_df.get('withdrawable_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if 'withdrawable_now_xtz' in locks_active_df.columns else 0
            remainder_now = locks_active_df.get('remainder_loss_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if 'remainder_loss_now_xtz' in locks_active_df.columns else 0
        else:
            active_locks = 0
            current_tvl = 0
            withdrawable_now = 0
            remainder_now = 0
        
        # Withdrawal stats
        total_withdrawals = len(self.removals_df) if not self.removals_df.empty else 0
        unique_users_withdrawn = self.removals_df['account'].nunique() if not self.removals_df.empty else 0
        total_claimed = self.removals_df['claimed_amount_xtz'].sum() if not self.removals_df.empty else 0
        total_forfeited = self.removals_df['forfeited_amount_xtz'].sum() if not self.removals_df.empty else 0
        avg_efficiency = self.removals_df['claim_efficiency'].mean() if not self.removals_df.empty else 0
        
        print(f"🎯 KEY METRICS:")
        print(f"   1. Currently live vesting schedules: {active_locks:,}")
        print(f"   2. Current TVL (XTZ in active locks): {current_tvl:.2f} XTZ")
        print(f"   3. Users who withdrew early: {unique_users_withdrawn:,}")
        print(f"   4. Total early withdrawals (events): {total_withdrawals:,}")
        print(f"   5. Total XTZ claimed early: {total_claimed:.2f} XTZ")
        print(f"   6. Total XTZ forfeited: {total_forfeited:.2f} XTZ")
        print(f"   7. Average claim efficiency: {avg_efficiency:.1f}%")
        print(f"   8. Withdrawable now: {withdrawable_now:.2f} XTZ ({(withdrawable_now/current_tvl*100 if current_tvl>0 else 0):.1f}% of TVL)")
        print(f"   9. Potential immediate burn: {remainder_now:.2f} XTZ ({(remainder_now/current_tvl*100 if current_tvl>0 else 0):.1f}% of TVL)")
        
        if not self.removals_df.empty:
            if 'vesting_duration_days' not in self.removals_df.columns and 'timestamp' in self.removals_df.columns and 'lock_date' in self.removals_df.columns:
                self.removals_df['timestamp'] = pd.to_datetime(self.removals_df['timestamp'])
                self.removals_df['lock_date'] = pd.to_datetime(self.removals_df['lock_date'])
                self.removals_df['vesting_duration_days'] = (
                    self.removals_df['timestamp'] - self.removals_df['lock_date']
                ).dt.days
            avg_duration = self.removals_df['vesting_duration_days'].mean()
            print(f"   7. Average time before claiming: {avg_duration:.1f} days")
        
        # Save report to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f'analysis_report_{timestamp}.txt'
        
        with open(report_file, 'w') as f:
            f.write("APPLXTZ SMART CONTRACT ANALYSIS REPORT\n")
            f.write("="*50 + "\n")
            f.write(f"Generated: {datetime.now()}\n\n")
            
            f.write("KEY FINDINGS:\n")
            f.write(f"1. Currently live vesting schedules: {active_locks:,}\n")
            f.write(f"2. Current TVL (XTZ in active locks): {current_tvl:.2f} XTZ\n")
            f.write(f"3. Users who withdrew early: {unique_users_withdrawn:,}\n")
            f.write(f"4. Total early withdrawals (events): {total_withdrawals:,}\n")
            f.write(f"5. Total XTZ claimed early: {total_claimed:.2f} XTZ\n")
            f.write(f"6. Total XTZ forfeited: {total_forfeited:.2f} XTZ\n")
            f.write(f"7. Average claim efficiency: {avg_efficiency:.1f}%\n")
            w_pct = (withdrawable_now/current_tvl*100 if current_tvl>0 else 0)
            r_pct = (remainder_now/current_tvl*100 if current_tvl>0 else 0)
            f.write(f"8. Withdrawable now: {withdrawable_now:.2f} XTZ ({w_pct:.1f}% of TVL)\n")
            f.write(f"9. Potential immediate burn: {remainder_now:.2f} XTZ ({r_pct:.1f}% of TVL)\n")
            if not self.removals_df.empty:
                f.write(f"7. Average time before claiming: {avg_duration:.1f} days\n")
        
        print(f"\n📄 Detailed report saved to: {report_file}")

def main():
    print("📊 APPLXTZ DATA ANALYZER")
    print("="*60)
    
    analyzer = DataAnalyzer()
    
    # Run all analyses
    analyzer.analyze_current_state()
    analyzer.analyze_early_withdrawals()
    analyzer.analyze_timing_patterns()
    analyzer.analyze_economic_impact()
    analyzer.generate_summary_report()
    
    print("\n🎉 Analysis complete!")
    print("📈 Next: Run chart_creator.py to create visualizations")

if __name__ == "__main__":
    main() 