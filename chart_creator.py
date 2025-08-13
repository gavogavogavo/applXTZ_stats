#!/usr/bin/env python3
"""
Script 3: Chart Creator
Creates visualizations from the collected data
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import glob
import os
from datetime import datetime

# Set style
plt.style.use('default')
sns.set_palette("husl")

class ChartCreator:
    def __init__(self):
        self.locks_df = None
        self.removals_df = None
        self.load_data()
    
    def load_data(self):
        """Load the most recent CSV files"""
        print("📊 Loading data for charts...")
        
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
        
        # Optional liquidity snapshots
        if os.path.exists('liquidity_snapshots.csv'):
            try:
                self.snapshots_df = pd.read_csv('liquidity_snapshots.csv', parse_dates=['timestamp'])
                print(f"✅ Loaded liquidity snapshots: {len(self.snapshots_df)} rows")
            except Exception as e:
                print(f"⚠️  Could not load liquidity snapshots: {e}")
                self.snapshots_df = pd.DataFrame()
        else:
            self.snapshots_df = pd.DataFrame()
    
    def prepare_data(self):
        """Prepare data for visualization"""
        if not self.locks_df.empty:
            self.locks_df['timestamp'] = pd.to_datetime(self.locks_df['timestamp'])
            self.locks_df['lock_date'] = pd.to_datetime(self.locks_df['lock_date'])
            # Deduplicate locks by (account, lock_timestamp) to avoid double counting
            self.locks_unique = self.locks_df.drop_duplicates(subset=['account', 'lock_timestamp'], keep='last')
            self.active_locks = self.locks_unique[self.locks_unique['is_active'] == True]
        else:
            self.locks_unique = self.locks_df
            self.active_locks = self.locks_df
        
        if not self.removals_df.empty:
            self.removals_df['timestamp'] = pd.to_datetime(self.removals_df['timestamp'])
            self.removals_df['lock_date'] = pd.to_datetime(self.removals_df['lock_date'])
            
            # Calculate vesting duration
            self.removals_df['vesting_duration_days'] = (
                self.removals_df['timestamp'] - self.removals_df['lock_date']
            ).dt.days
    
    def create_vesting_overview_chart(self):
        """Create overview of vesting activity over time"""
        if self.locks_df.empty and self.removals_df.empty:
            print("❌ No data available for charts")
            return
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # Lock creation timeline
        if not self.locks_df.empty:
            locks_by_date = self.locks_df.groupby(self.locks_df['timestamp'].dt.date).size()
            ax1.plot(locks_by_date.index, locks_by_date.values, marker='o', linewidth=2, markersize=4)
            ax1.set_title('Lock Creation Activity Over Time', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Number of Locks Created')
            ax1.grid(True, alpha=0.3)
        
        # Lock removal timeline
        if not self.removals_df.empty:
            removals_by_date = self.removals_df.groupby(self.removals_df['timestamp'].dt.date).size()
            ax2.plot(removals_by_date.index, removals_by_date.values, marker='s', linewidth=2, markersize=4, color='red')
            ax2.set_title('Lock Removal Activity Over Time', fontsize=14, fontweight='bold')
            ax2.set_ylabel('Number of Locks Removed')
            ax2.set_xlabel('Date')
            ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('vesting_activity_timeline.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: vesting_activity_timeline.png")
    
    def create_amount_distribution_charts(self):
        """Create charts showing amount distributions"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Active lock amounts distribution
        if not self.locks_df.empty:
            active_locks = self.locks_df[self.locks_df['is_active'] == True]
            if not active_locks.empty:
                axes[0,0].hist(active_locks['current_amount_xtz'], bins=30, alpha=0.7, color='blue')
                axes[0,0].set_title('Distribution of Active Lock Amounts', fontweight='bold')
                axes[0,0].set_xlabel('XTZ Amount')
                axes[0,0].set_ylabel('Number of Locks')
                axes[0,0].grid(True, alpha=0.3)
        
        # Original lock amounts distribution
        if not self.removals_df.empty:
            axes[0,1].hist(self.removals_df['original_amount_xtz'], bins=30, alpha=0.7, color='green')
            axes[0,1].set_title('Distribution of Original Lock Amounts', fontweight='bold')
            axes[0,1].set_xlabel('XTZ Amount')
            axes[0,1].set_ylabel('Number of Locks')
            axes[0,1].grid(True, alpha=0.3)
        
        # Claim efficiency distribution
        if not self.removals_df.empty:
            axes[1,0].hist(self.removals_df['claim_efficiency'], bins=20, alpha=0.7, color='orange')
            axes[1,0].set_title('Distribution of Claim Efficiency', fontweight='bold')
            axes[1,0].set_xlabel('Claim Efficiency (%)')
            axes[1,0].set_ylabel('Number of Claims')
            axes[1,0].grid(True, alpha=0.3)
        
        # Vesting duration distribution
        if not self.removals_df.empty:
            axes[1,1].hist(self.removals_df['vesting_duration_days'], bins=30, alpha=0.7, color='purple')
            axes[1,1].set_title('Distribution of Vesting Duration', fontweight='bold')
            axes[1,1].set_xlabel('Days Before Claiming')
            axes[1,1].set_ylabel('Number of Claims')
            axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('amount_distributions.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: amount_distributions.png")
    
    def create_economic_analysis_charts(self):
        """Create charts for economic analysis"""
        if self.removals_df.empty:
            print("❌ No removal data for economic charts")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Claimed vs Forfeited amounts
        total_claimed = self.removals_df['claimed_amount_xtz'].sum()
        total_forfeited = self.removals_df['forfeited_amount_xtz'].sum()
        
        labels = ['Claimed by Users', 'Forfeited to Protocol']
        sizes = [total_claimed, total_forfeited]
        colors = ['lightblue', 'lightcoral']
        
        axes[0,0].pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        axes[0,0].set_title('Distribution of Value: Claimed vs Forfeited', fontweight='bold')
        
        # Efficiency vs Amount scatter
        axes[0,1].scatter(self.removals_df['original_amount_xtz'], self.removals_df['claim_efficiency'], 
                         alpha=0.6, s=30)
        axes[0,1].set_title('Claim Efficiency vs Original Amount', fontweight='bold')
        axes[0,1].set_xlabel('Original Amount (XTZ)')
        axes[0,1].set_ylabel('Claim Efficiency (%)')
        axes[0,1].grid(True, alpha=0.3)
        
        # Efficiency vs Duration scatter
        axes[1,0].scatter(self.removals_df['vesting_duration_days'], self.removals_df['claim_efficiency'], 
                         alpha=0.6, s=30, color='green')
        axes[1,0].set_title('Claim Efficiency vs Vesting Duration', fontweight='bold')
        axes[1,0].set_xlabel('Days Before Claiming')
        axes[1,0].set_ylabel('Claim Efficiency (%)')
        axes[1,0].grid(True, alpha=0.3)
        
        # Protocol revenue over time
        revenue_by_date = self.removals_df.groupby(self.removals_df['timestamp'].dt.date)['forfeited_amount_xtz'].sum()
        axes[1,1].plot(revenue_by_date.index, revenue_by_date.values, marker='o', linewidth=2, color='red')
        axes[1,1].set_title('Protocol Revenue from Forfeitures Over Time', fontweight='bold')
        axes[1,1].set_xlabel('Date')
        axes[1,1].set_ylabel('XTZ Forfeited')
        axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('economic_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: economic_analysis.png")

    def create_liquidity_now_chart(self):
        """If snapshots exist, plot time series; else plot single snapshot."""
        if self.locks_df.empty:
            print("❌ No lock data for liquidity chart")
            return
        if 'withdrawable_now_xtz' not in self.locks_df.columns or 'remainder_loss_now_xtz' not in self.locks_df.columns:
            print("⚠️  Missing withdrawable/burn columns; skipping liquidity chart")
            return

        # Time series from snapshots if available
        if hasattr(self, 'snapshots_df') and not self.snapshots_df.empty:
            df = self.snapshots_df.sort_values('timestamp')
            plt.figure(figsize=(12,6))
            plt.stackplot(df['timestamp'], df['withdrawable_now_xtz'], df['potential_burn_xtz'], labels=['Withdrawable now','Potential immediate burn'])
            plt.plot(df['timestamp'], df['tvl_locked_xtz'], color='black', linewidth=2, label='TVL (locked)')
            plt.title('Liquidity Now Over Time', fontsize=14, fontweight='bold')
            plt.ylabel('XTZ')
            plt.xlabel('Timestamp')
            plt.legend(loc='upper left')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig('liquidity_now.png', dpi=300, bbox_inches='tight')
            plt.close()
            print("✅ Created: liquidity_now.png")
            return

        # Fallback: single snapshot
        df_active = getattr(self, 'active_locks', None)
        if df_active is None or df_active.empty:
            df_active = self.locks_df[self.locks_df['is_active'] == True]

        tvl = df_active.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
        withdrawable = df_active.get('withdrawable_now_xtz', pd.Series(dtype=float)).fillna(0).sum()
        remainder = df_active.get('remainder_loss_now_xtz', pd.Series(dtype=float)).fillna(0).sum()
        parts_total = withdrawable + remainder
        delta = tvl - parts_total

        # Build a single stacked bar
        plt.figure(figsize=(10,6))
        categories = ['Now']
        bar1 = plt.bar(categories, withdrawable, color='#F29E9E', label='Withdrawable now')
        bar2 = plt.bar(categories, remainder, bottom=withdrawable, color='#B58B2A', label='Potential immediate burn')
        ax = plt.gca()
        # Annotate TVL as a horizontal line across the bar
        ax.axhline(y=tvl, color='black', linewidth=2, label='TVL (locked)')
        # Add numeric annotations with percentages
        pct_w = (withdrawable/parts_total*100.0) if parts_total > 0 else 0.0
        pct_r = (remainder/parts_total*100.0) if parts_total > 0 else 0.0
        plt.text(0, withdrawable/2, f"{withdrawable:.0f} XTZ\n({pct_w:.1f}%)", ha='center', va='center', fontsize=11, color='black')
        plt.text(0, withdrawable + remainder/2, f"{remainder:.0f} XTZ\n({pct_r:.1f}%)", ha='center', va='center', fontsize=11, color='black')
        # TVL label just above the line, centered
        plt.text(0, tvl * 1.01, f"TVL {tvl:.0f} XTZ", ha='center', va='bottom', fontsize=11, color='black')
        # If numbers don't add up, show a small note
        if abs(delta) > max(1.0, 0.005 * tvl):
            plt.text(0, (tvl if tvl>0 else parts_total) * 0.02, f"Δ={delta:.0f} XTZ (tvl - parts)", ha='center', fontsize=9, color='red')
        plt.title('Liquidity Now: Withdrawable vs Potential Burn vs TVL', fontsize=14, fontweight='bold')
        plt.ylabel('XTZ')
        plt.legend(loc='upper right')
        plt.ylim(0, max(tvl, parts_total) * 1.15)
        plt.grid(True, axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig('liquidity_now.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: liquidity_now.png")

    def create_withdrawals_over_time_chart(self):
        """Plot early withdrawals count vs claimed/forfeited over time"""
        if self.removals_df.empty:
            print("❌ No removal data for withdrawals-over-time chart")
            return
        df = self.removals_df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        by_date_count = df.groupby(df['timestamp'].dt.date).size()
        by_date_claimed = df.groupby(df['timestamp'].dt.date)['claimed_amount_xtz'].sum()
        by_date_forfeited = df.groupby(df['timestamp'].dt.date)['forfeited_amount_xtz'].sum()

        fig, ax1 = plt.subplots(figsize=(12,6))
        ax1.bar(by_date_count.index, by_date_count.values, color='gray', alpha=0.4, label='Withdrawal count')
        ax1.set_ylabel('Count')
        ax1.set_xlabel('Date')
        ax1.grid(True, alpha=0.3)

        ax2 = ax1.twinx()
        ax2.plot(by_date_claimed.index, by_date_claimed.values, color='green', linewidth=2, label='Claimed XTZ')
        ax2.plot(by_date_forfeited.index, by_date_forfeited.values, color='red', linewidth=2, label='Forfeited XTZ')
        ax2.set_ylabel('XTZ')

        lines, labels = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines + lines2, labels + labels2, loc='upper left')
        plt.title('Early Withdrawals: Count vs Claimed vs Forfeited', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('withdrawals_over_time.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: withdrawals_over_time.png")
    
    def create_user_behavior_charts(self):
        """Create charts showing user behavior patterns"""
        if self.removals_df.empty:
            print("❌ No removal data for user behavior charts")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Timing distribution
        timing_bins = [0, 1, 7, 30, 90, 180, float('inf')]
        timing_labels = ['≤1 day', '2-7 days', '8-30 days', '31-90 days', '91-180 days', '>180 days']
        
        timing_counts = pd.cut(self.removals_df['vesting_duration_days'], bins=timing_bins, labels=timing_labels).value_counts()
        
        axes[0,0].bar(timing_counts.index, timing_counts.values, color='skyblue')
        axes[0,0].set_title('When Users Claim Their Tokens', fontweight='bold')
        axes[0,0].set_xlabel('Time Before Claiming')
        axes[0,0].set_ylabel('Number of Claims')
        axes[0,0].tick_params(axis='x', rotation=45)
        
        # Efficiency distribution
        efficiency_bins = [0, 20, 40, 60, 80, 100]
        efficiency_labels = ['0-20%', '21-40%', '41-60%', '61-80%', '81-100%']
        
        efficiency_counts = pd.cut(self.removals_df['claim_efficiency'], bins=efficiency_bins, labels=efficiency_labels).value_counts()
        
        axes[0,1].bar(efficiency_counts.index, efficiency_counts.values, color='lightgreen')
        axes[0,1].set_title('Distribution of Claim Efficiency', fontweight='bold')
        axes[0,1].set_xlabel('Claim Efficiency')
        axes[0,1].set_ylabel('Number of Claims')
        
        # Top users by amount claimed
        top_users = self.removals_df.groupby('account')['claimed_amount_xtz'].sum().sort_values(ascending=False).head(10)
        
        axes[1,0].barh(range(len(top_users)), top_users.values, color='gold')
        axes[1,0].set_title('Top 10 Users by Amount Claimed', fontweight='bold')
        axes[1,0].set_xlabel('XTZ Claimed')
        axes[1,0].set_ylabel('User Address')
        axes[1,0].set_yticks(range(len(top_users)))
        axes[1,0].set_yticklabels([addr[:8] + '...' for addr in top_users.index])
        
        # Top users by forfeited amount
        top_forfeiters = self.removals_df.groupby('account')['forfeited_amount_xtz'].sum().sort_values(ascending=False).head(10)
        
        axes[1,1].barh(range(len(top_forfeiters)), top_forfeiters.values, color='lightcoral')
        axes[1,1].set_title('Top 10 Users by Amount Forfeited', fontweight='bold')
        axes[1,1].set_xlabel('XTZ Forfeited')
        axes[1,1].set_ylabel('User Address')
        axes[1,1].set_yticks(range(len(top_forfeiters)))
        axes[1,1].set_yticklabels([addr[:8] + '...' for addr in top_forfeiters.index])
        
        plt.tight_layout()
        plt.savefig('user_behavior.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: user_behavior.png")

    def create_state_pie_chart(self):
        """Pie of Locked now (TVL) vs Claimed (lifetime) vs Forfeited (lifetime)"""
        if self.locks_df.empty and self.removals_df.empty:
            print("❌ No data for state pie chart")
            return
        locked_now = 0.0
        if not self.locks_df.empty:
            locks_unique = self.locks_df.drop_duplicates(subset=['account', 'lock_timestamp'], keep='last')
            active = locks_unique[locks_unique['is_active'] == True]
            locked_now = active.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
        claimed_total = 0.0
        forfeited_total = 0.0
        if not self.removals_df.empty:
            claimed_total = self.removals_df.get('claimed_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
            forfeited_total = self.removals_df.get('forfeited_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()

        labels = ['Locked now (TVL)', 'Claimed (lifetime)', 'Forfeited (lifetime)']
        sizes = [locked_now, claimed_total, forfeited_total]
        colors = ['#4C78A8', '#72B7B2', '#E45756']
        if sum(sizes) <= 0:
            print("⚠️  Nothing to plot for state pie")
            return
        plt.figure(figsize=(9,7))
        total = sum(sizes)
        # Hide text labels for very small slices to avoid overlap; legend shows all
        display_labels = []
        for i, v in enumerate(sizes):
            pct = (v / total * 100.0) if total else 0.0
            display_labels.append(labels[i] if pct >= 5 else '')
        def _autopct_pct(pct):
            return f"{pct:.1f}%" if pct >= 2 else ''
        wedges, texts, autotexts = plt.pie(
            sizes,
            labels=display_labels,
            colors=colors,
            autopct=_autopct_pct,
            startangle=90,
            labeldistance=1.08,
            pctdistance=0.75,
            textprops={"fontsize": 10},
            wedgeprops=dict(linewidth=1, edgecolor="white")
        )
        # Compose legend with absolute amounts and percentages
        def pct_str(value):
            return f"{(value/total*100.0):.1f}%" if total > 0 else "0.0%"
        legend_labels = [
            f"Locked now (TVL): {locked_now:.2f} XTZ ({pct_str(locked_now)})",
            f"Claimed (lifetime): {claimed_total:.2f} XTZ ({pct_str(claimed_total)})",
            f"Forfeited (lifetime): {forfeited_total:.2f} XTZ ({pct_str(forfeited_total)})"
        ]
        plt.legend(wedges, legend_labels, loc='center left', bbox_to_anchor=(1, 0.5), frameon=False)
        plt.title('Locked vs Claimed vs Forfeited', fontweight='bold')
        plt.tight_layout()
        plt.savefig('state_pie.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: state_pie.png")
    
    def create_summary_dashboard(self):
        """Create a summary dashboard with key metrics"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Current state summary
        if not self.locks_unique.empty:
            active_locks_count = len(self.active_locks)
            current_tvl = self.active_locks.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
            withdrawable_now = self.active_locks.get('withdrawable_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if 'withdrawable_now_xtz' in self.active_locks.columns else 0
            remainder_now = self.active_locks.get('remainder_loss_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if 'remainder_loss_now_xtz' in self.active_locks.columns else 0
            
            axes[0,0].text(0.5, 0.78, f'Active Locks: {active_locks_count:,}', ha='center', va='center', fontsize=16, fontweight='bold')
            axes[0,0].text(0.5, 0.58, f'TVL (locked): {current_tvl:.2f} XTZ', ha='center', va='center', fontsize=14)
            axes[0,0].text(0.5, 0.40, f'Withdrawable now: {withdrawable_now:.2f} XTZ', ha='center', va='center', fontsize=14)
            axes[0,0].text(0.5, 0.24, f'Potential burn now: {remainder_now:.2f} XTZ', ha='center', va='center', fontsize=14)
            axes[0,0].text(0.5, 0.10, f'Total Locks Seen: {len(self.locks_unique):,}', ha='center', va='center', fontsize=12)
            axes[0,0].set_title('Current Vesting State', fontweight='bold')
            axes[0,0].axis('off')
        
        # Withdrawal summary
        if not self.removals_df.empty:
            total_withdrawals = len(self.removals_df)
            unique_users = self.removals_df['account'].nunique()
            total_claimed = self.removals_df['claimed_amount_xtz'].sum()
            total_forfeited = self.removals_df['forfeited_amount_xtz'].sum()
            
            axes[0,1].text(0.5, 0.8, f'Total Withdrawals: {total_withdrawals:,}', ha='center', va='center', fontsize=16, fontweight='bold')
            axes[0,1].text(0.5, 0.6, f'Unique Users: {unique_users:,}', ha='center', va='center', fontsize=14)
            axes[0,1].text(0.5, 0.4, f'Total Claimed: {total_claimed:.2f} XTZ', ha='center', va='center', fontsize=14)
            axes[0,1].text(0.5, 0.2, f'Total Forfeited: {total_forfeited:.2f} XTZ', ha='center', va='center', fontsize=14)
            axes[0,1].set_title('Withdrawal Summary', fontweight='bold')
            axes[0,1].axis('off')
        
        # Efficiency summary
        if not self.removals_df.empty:
            avg_efficiency = self.removals_df['claim_efficiency'].mean()
            avg_duration = self.removals_df['vesting_duration_days'].mean()
            
            axes[1,0].text(0.5, 0.7, f'Avg Efficiency: {avg_efficiency:.1f}%', ha='center', va='center', fontsize=16, fontweight='bold')
            axes[1,0].text(0.5, 0.5, f'Avg Duration: {avg_duration:.1f} days', ha='center', va='center', fontsize=14)
            axes[1,0].text(0.5, 0.3, f'Protocol Revenue: {total_forfeited:.2f} XTZ', ha='center', va='center', fontsize=14)
            axes[1,0].set_title('Performance Metrics', fontweight='bold')
            axes[1,0].axis('off')
        
        # Quick stats
        if not self.removals_df.empty:
            immediate_claims = len(self.removals_df[self.removals_df['vesting_duration_days'] <= 1])
            high_efficiency = len(self.removals_df[self.removals_df['claim_efficiency'] >= 80])
            
            axes[1,1].text(0.5, 0.8, f'Immediate Claims: {immediate_claims:,}', ha='center', va='center', fontsize=14)
            axes[1,1].text(0.5, 0.6, f'High Efficiency: {high_efficiency:,}', ha='center', va='center', fontsize=14)
            axes[1,1].text(0.5, 0.4, f'Success Rate: {(high_efficiency/total_withdrawals)*100:.1f}%', ha='center', va='center', fontsize=14)
            axes[1,1].set_title('Quick Stats', fontweight='bold')
            axes[1,1].axis('off')
        
        plt.tight_layout()
        plt.savefig('summary_dashboard.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ Created: summary_dashboard.png")
    
    def create_all_charts(self):
        """Create all charts"""
        print("\n🎨 Creating visualizations...")
        
        self.prepare_data()
        
        self.create_vesting_overview_chart()
        self.create_amount_distribution_charts()
        self.create_liquidity_now_chart()
        self.create_economic_analysis_charts()
        self.create_withdrawals_over_time_chart()
        self.create_state_pie_chart()
        self.create_user_behavior_charts()
        self.create_summary_dashboard()
        
        print("\n🎉 All charts created!")
        print("📁 Generated files:")
        print("   - vesting_activity_timeline.png")
        print("   - amount_distributions.png")
        print("   - liquidity_now.png")
        print("   - economic_analysis.png")
        print("   - withdrawals_over_time.png")
        print("   - state_pie.png")
        print("   - user_behavior.png")
        print("   - summary_dashboard.png")

def main():
    print("🎨 APPLXTZ CHART CREATOR")
    print("="*60)
    
    creator = ChartCreator()
    creator.create_all_charts()
    
    print("\n📈 All visualizations complete!")

if __name__ == "__main__":
    main() 