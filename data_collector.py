#!/usr/bin/env python3
"""
Script 1: Data Collector
Collects LockCreated and LockRemoved events with XTZ amounts
"""

import pandas as pd
from web3 import Web3
from datetime import datetime
import time
import signal
import sys
import os

# Configuration
CONTRACT_ADDRESS = "0xcFD2f5FAF6D92D963238E74321325A90BA67fCA3"
# Underlying WXTZ address used to detect user redemptions in receipts
WXTZ_ADDRESS = "0xc9B53AB2679f573e480d01e0f49e2B5CFB7a3EAb"
RPC_URL = "RPC URL"
START_BLOCK = 21830000  # Contract deployment block

# RPC Optimization settings based on server config
RPC_CONFIG = {
    'max_blocks_per_chunk': 100000,
    'max_logs_per_chunk': 100000,
    'request_timeout': 30,
    'batch_size': 1000
}

# ABI for events and functions - using the full ABI you provided
import json

# Parse the JSON ABI string to convert false/true to False/True
ABI_JSON = '[{"inputs":[{"internalType":"address","name":"_evc","type":"address"},{"internalType":"address","name":"_owner","type":"address"},{"internalType":"address","name":"_receiver","type":"address"},{"internalType":"address","name":"_underlying","type":"address"},{"internalType":"string","name":"_name","type":"string"},{"internalType":"string","name":"_symbol","type":"string"}],"stateMutability":"nonpayable","type":"constructor"},{"inputs":[],"name":"ControllerDisabled","type":"error"},{"inputs":[{"internalType":"address","name":"spender","type":"address"},{"internalType":"uint256","name":"allowance","type":"uint256"},{"internalType":"uint256","name":"needed","type":"uint256"}],"name":"ERC20InsufficientAllowance","type":"error"},{"inputs":[{"internalType":"address","name":"sender","type":"address"},{"internalType":"uint256","name":"balance","type":"uint256"},{"internalType":"uint256","name":"needed","type":"uint256"}],"name":"ERC20InsufficientBalance","type":"error"},{"inputs":[{"internalType":"address","name":"approver","type":"address"}],"name":"ERC20InvalidApprover","type":"error"},{"inputs":[{"internalType":"address","name":"receiver","type":"address"}],"name":"ERC20InvalidReceiver","type":"error"},{"inputs":[{"internalType":"address","name":"sender","type":"address"}],"name":"ERC20InvalidSender","type":"error"},{"inputs":[{"internalType":"address","name":"spender","type":"address"}],"name":"ERC20InvalidSpender","type":"error"},{"inputs":[{"internalType":"address","name":"token","type":"address"}],"name":"ERC20InvalidUnderlying","type":"error"},{"inputs":[],"name":"EVC_InvalidAddress","type":"error"},{"inputs":[{"internalType":"bytes32","name":"key","type":"bytes32"}],"name":"EnumerableMapNonexistentKey","type":"error"},{"inputs":[],"name":"InvalidWhitelistStatus","type":"error"},{"inputs":[],"name":"NotAuthorized","type":"error"},{"inputs":[{"internalType":"address","name":"owner","type":"address"}],"name":"OwnableInvalidOwner","type":"error"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"OwnableUnauthorizedAccount","type":"error"},{"inputs":[],"name":"RemainderLossNotAllowed","type":"error"},{"inputs":[{"internalType":"address","name":"token","type":"address"}],"name":"SafeERC20FailedOperation","type":"error"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"owner","type":"address"},{"indexed":true,"internalType":"address","name":"spender","type":"address"},{"indexed":false,"internalType":"uint256","name":"value","type":"uint256"}],"name":"Approval","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"account","type":"address"},{"indexed":false,"internalType":"uint256","name":"lockTimestamp","type":"uint256"}],"name":"LockCreated","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"account","type":"address"},{"indexed":false,"internalType":"uint256","name":"lockTimestamp","type":"uint256"}],"name":"LockRemoved","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"previousOwner","type":"address"},{"indexed":true,"internalType":"address","name":"newOwner","type":"address"}],"name":"OwnershipTransferred","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"remainderReceiver","type":"address"}],"name":"RemainderReceiverSet","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"from","type":"address"},{"indexed":true,"internalType":"address","name":"to","type":"address"},{"indexed":false,"internalType":"uint256","name":"value","type":"uint256"}],"name":"Transfer","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"account","type":"address"},{"indexed":false,"internalType":"uint256","name":"status","type":"uint256"}],"name":"WhitelistStatusSet","type":"event"},{"inputs":[],"name":"EVC","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"WHITELIST_STATUS_ADMIN","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"WHITELIST_STATUS_DISTRIBUTOR","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"WHITELIST_STATUS_NONE","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"owner","type":"address"},{"internalType":"address","name":"spender","type":"address"}],"name":"allowance","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"spender","type":"address"},{"internalType":"uint256","name":"value","type":"uint256"}],"name":"approve","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"balanceOf","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"decimals","outputs":[{"internalType":"uint8","name":"","type":"uint8"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256","name":"amount","type":"uint256"}],"name":"depositFor","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256","name":"lockTimestamp","type":"uint256"}],"name":"getLockedAmountByLockTimestamp","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"getLockedAmounts","outputs":[{"internalType":"uint256[]","name":"","type":"uint256[]"},{"internalType":"uint256[]","name":"","type":"uint256[]"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"getLockedAmountsLength","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"getLockedAmountsLockTimestamps","outputs":[{"internalType":"uint256[]","name":"","type":"uint256[]"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256","name":"lockTimestamp","type":"uint256"}],"name":"getWithdrawAmountsByLockTimestamp","outputs":[{"internalType":"uint256","name":"","type":"uint256"},{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"name","outputs":[{"internalType":"string","name":"","type":"string"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"owner","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"remainderReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"renounceOwnership","outputs":[],"stateMutability":"pure","type":"function"},{"inputs":[{"internalType":"address","name":"_remainderReceiver","type":"address"}],"name":"setRemainderReceiver","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256","name":"status","type":"uint256"}],"name":"setWhitelistStatus","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"status","type":"uint256"}],"name":"setWhitelistStatus","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"symbol","outputs":[{"internalType":"string","name":"","type":"string"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"totalSupply","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"to","type":"address"},{"internalType":"uint256","name":"amount","type":"uint256"}],"name":"transfer","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"from","type":"address"},{"internalType":"address","name":"to","type":"address"},{"internalType":"uint256","name":"amount","type":"uint256"}],"name":"transferFrom","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"newOwner","type":"address"}],"name":"transferOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"underlying","outputs":[{"internalType":"contract IERC20","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"","type":"address"}],"name":"whitelistStatus","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256","name":"amount","type":"uint256"}],"name":"withdrawTo","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256","name":"lockTimestamp","type":"uint256"},{"internalType":"bool","name":"allowRemainderLoss","type":"bool"}],"name":"withdrawToByLockTimestamp","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"account","type":"address"},{"internalType":"uint256[]","name":"lockTimestamps","type":"uint256[]"},{"internalType":"bool","name":"allowRemainderLoss","type":"bool"}],"name":"withdrawToByLockTimestamps","outputs":[{"internalType":"bool","name":"","type":"bool"}],"stateMutability":"nonpayable","type":"function"}]'

ABI = json.loads(ABI_JSON)

class DataCollector:
    def __init__(self):
        # Optimized Web3 connection with proper settings
        provider = Web3.HTTPProvider(
            RPC_URL,
            request_kwargs={
                'timeout': RPC_CONFIG['request_timeout'],
                'headers': {'Content-Type': 'application/json'}
            }
        )
        self.w3 = Web3(provider)
        self.contract = self.w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)
        self.contract_address = CONTRACT_ADDRESS
        self.locks_df = pd.DataFrame()
        self.removals_df = pd.DataFrame()
        # Buffers to hold decoded events even if collection is interrupted mid-fetch
        self.partial_decoded = {
            'LockCreated': [],
            'LockRemoved': []
        }
        print(f"✅ Connected to RPC: {self.w3.is_connected()}")
        print(f"📊 Current block: {self.w3.eth.block_number}")
        print(f"⚡ Optimized for: {RPC_CONFIG['max_blocks_per_chunk']:,} blocks/chunk, {RPC_CONFIG['max_logs_per_chunk']:,} logs/chunk")
    
    def get_events(self, event_name, from_block, to_block='latest'):
        """Get events using eth_getLogs"""
        print(f"🔍 Fetching {event_name} events from block {from_block:,}...")
        
        if to_block == 'latest':
            to_block = self.w3.eth.block_number
        
        # Get event signature
        event_abi = None
        for item in self.contract.abi:
            if item.get('type') == 'event' and item.get('name') == event_name:
                event_abi = item
                break
        
        if not event_abi:
            print(f"❌ Could not find event ABI for {event_name}")
            return []
        
        # Calculate topic0
        event_signature = f"{event_abi['name']}({','.join([input['type'] for input in event_abi['inputs']])})"
        topic0 = self.w3.keccak(text=event_signature).hex()
        
        # Fetch events in chunks - optimized for RPC limits
        chunk_size = RPC_CONFIG['max_blocks_per_chunk']
        max_logs_per_chunk = RPC_CONFIG['max_logs_per_chunk']
        all_events = []
        current_from = from_block
        
        while current_from <= to_block:
            current_to = min(current_from + chunk_size - 1, to_block)
            
            try:
                # Optimized request with proper parameters
                logs = self.w3.eth.get_logs({
                    'fromBlock': hex(current_from),
                    'toBlock': hex(current_to),
                    'address': self.contract_address,
                    'topics': [topic0]
                })
                
                # Check if we hit the logs limit and need to reduce chunk size
                if len(logs) >= max_logs_per_chunk:
                    print(f"⚠️  Hit logs limit ({len(logs)}), reducing chunk size...")
                    # Reduce chunk size for next iteration
                    chunk_size = max(chunk_size // 2, 1000)
                    current_to = current_from + chunk_size - 1
                    continue
                
                # Decode events efficiently
                decoded_count = 0
                for log in logs:
                    try:
                        decoded = self.contract.events[event_name].process_log(log)
                        all_events.append(decoded)
                        # Store in buffers so we can save partial CSVs on Ctrl+C
                        if event_name in self.partial_decoded:
                            self.partial_decoded[event_name].append(decoded)
                        decoded_count += 1
                    except Exception as e:
                        # Skip malformed logs silently for speed
                        continue
                
                print(f"  ✓ Found {len(logs)} logs, decoded {decoded_count} events in blocks {current_from:,}-{current_to:,}")
                current_from = current_to + 1
                
                # Small delay to avoid overwhelming the RPC
                time.sleep(0.01)
                
            except Exception as e:
                print(f"Error fetching logs: {e}")
                # Reduce chunk size on error and retry
                chunk_size = max(chunk_size // 2, 1000)
                if chunk_size < 1000:
                    print(f"❌ Chunk size too small, stopping")
                    break
                continue
        
        print(f"✅ Total {event_name} events found: {len(all_events)}")
        return all_events

    def _buffer_to_dataframe(self, event_name):
        """Convert buffered decoded events to a DataFrame with core fields.
        This is used for partial saves when interrupted during log fetching.
        """
        buffered = self.partial_decoded.get(event_name, [])
        if not buffered:
            return pd.DataFrame()

        rows = []
        for ev in buffered:
            try:
                block_number = ev['blockNumber']
                tx_hash = ev['transactionHash'].hex()
                account = ev['args'].get('account')
                lock_timestamp = int(ev['args'].get('lockTimestamp')) if 'lockTimestamp' in ev['args'] else None
                # Safely fetch block timestamp; if it fails, leave as None
                try:
                    block = self.w3.eth.get_block(block_number)
                    ts = datetime.fromtimestamp(block['timestamp'])
                except Exception:
                    ts = None
                lock_date = datetime.fromtimestamp(lock_timestamp) if lock_timestamp else None

                if event_name == 'LockCreated':
                    # Try to enrich with current amount at interrupt time
                    current_amount = None
                    is_active = None
                    if account is not None and lock_timestamp is not None:
                        try:
                            raw_amt = self.contract.functions.getLockedAmountByLockTimestamp(account, lock_timestamp).call()
                            current_amount = raw_amt / 1e18
                            is_active = current_amount > 0
                        except Exception:
                            pass
                    rows.append({
                        'tx_hash': tx_hash,
                        'block_number': block_number,
                        'timestamp': ts,
                        'account': account,
                        'lock_timestamp': lock_timestamp,
                        'lock_date': lock_date,
                        'current_amount_xtz': current_amount,
                        'is_active': is_active
                    })
                elif event_name == 'LockRemoved':
                    # Try to parse amounts from tx receipt similar to main flow
                    original_amount = None
                    claimed_amount = None
                    forfeited_amount = None
                    claim_efficiency = None
                    try:
                        receipt = self.w3.eth.get_transaction_receipt(tx_hash)
                        tmp_original = 0
                        tmp_claimed = 0
                        for log in receipt['logs']:
                            # applXTZ burn
                            if log['address'].lower() == CONTRACT_ADDRESS.lower():
                                try:
                                    decoded = self.contract.events.Transfer().process_log(log)
                                    if decoded['args']['to'] == '0x0000000000000000000000000000000000000000':
                                        tmp_original = decoded['args']['value'] / 1e18
                                except Exception:
                                    pass
                            # WXTZ transfer to user (underlying address hardcoded here)
                            elif log['address'].lower() == '0xc9b53ab2679f573e480d01e0f49e2b5cfb7a3eab':
                                try:
                                    decoded = self.contract.events.Transfer().process_log(log)
                                    if decoded['args']['to'] == account:
                                        tmp_claimed = decoded['args']['value'] / 1e18
                                except Exception:
                                    pass
                        original_amount = tmp_original
                        claimed_amount = tmp_claimed
                        forfeited_amount = (original_amount - claimed_amount) if (original_amount is not None and claimed_amount is not None) else None
                        if original_amount and original_amount > 0:
                            claim_efficiency = (claimed_amount / original_amount) * 100
                    except Exception:
                        pass
                    rows.append({
                        'tx_hash': tx_hash,
                        'block_number': block_number,
                        'timestamp': ts,
                        'account': account,
                        'lock_timestamp': lock_timestamp,
                        'lock_date': lock_date,
                        'original_amount_xtz': original_amount,
                        'claimed_amount_xtz': claimed_amount,
                        'forfeited_amount_xtz': forfeited_amount,
                        'claim_efficiency': claim_efficiency
                    })
            except Exception:
                continue

        return pd.DataFrame(rows)
    
    def collect_lock_created_events(self):
        """Collect LockCreated events with amounts"""
        print("\n" + "="*60)
        print("COLLECTING LOCK CREATED EVENTS")
        print("="*60)
        
        events = self.get_events('LockCreated', START_BLOCK)
        
        if not events:
            return pd.DataFrame()
        
        data = []
        for i, event in enumerate(events):
            try:
                # Get block info
                block = self.w3.eth.get_block(event['blockNumber'])
                
                # Get current locked amount and withdrawable-now metrics
                try:
                    current_amount = self.contract.functions.getLockedAmountByLockTimestamp(
                        event['args']['account'], 
                        event['args']['lockTimestamp']
                    ).call() / 1e18
                except:
                    current_amount = 0

                withdrawable_now = None
                remainder_loss_now = None
                try:
                    w_now, rem_loss = self.contract.functions.getWithdrawAmountsByLockTimestamp(
                        event['args']['account'],
                        event['args']['lockTimestamp']
                    ).call()
                    withdrawable_now = w_now / 1e18
                    remainder_loss_now = rem_loss / 1e18
                except Exception:
                    pass
                
                # Progress update less frequently for speed
                if (i + 1) % 500 == 0:
                    print(f"  Processed {i + 1}/{len(events)} events")
                
                data.append({
                    'tx_hash': event['transactionHash'].hex(),
                    'block_number': event['blockNumber'],
                    'timestamp': datetime.fromtimestamp(block['timestamp']),
                    'account': event['args']['account'],
                    'lock_timestamp': event['args']['lockTimestamp'],
                    'lock_date': datetime.fromtimestamp(event['args']['lockTimestamp']),
                    'current_amount_xtz': current_amount,
                    'is_active': current_amount > 0,  # Still has funds
                    'withdrawable_now_xtz': withdrawable_now,
                    'remainder_loss_now_xtz': remainder_loss_now
                })
                
                # Save incrementally every 100 events
                if (i + 1) % 100 == 0:
                    temp_df = pd.DataFrame(data)
                    self.locks_df = temp_df
                    print(f"  💾 Saved {len(temp_df)} events so far...")
                    
            except Exception as e:
                print(f"Error processing event {i}: {e}")
                continue
        
        df = pd.DataFrame(data)
        self.locks_df = df
        print(f"✅ Collected {len(df)} LockCreated events")
        return df
    
    def collect_lock_removed_events(self):
        """Collect LockRemoved events with amounts from transaction logs"""
        print("\n" + "="*60)
        print("COLLECTING LOCK REMOVED EVENTS")
        print("="*60)
        
        events = self.get_events('LockRemoved', START_BLOCK)
        
        if not events:
            return pd.DataFrame()
        
        data = []
        for i, event in enumerate(events):
            try:
                # Get block info
                block = self.w3.eth.get_block(event['blockNumber'])
                
                # Get amounts from transaction logs
                tx_hash = event['transactionHash'].hex()
                receipt = self.w3.eth.get_transaction_receipt(tx_hash)
                
                original_amount = 0.0
                claimed_amount = 0.0
                
                # Parse logs for amounts
                for log in receipt['logs']:
                    if log['address'].lower() == CONTRACT_ADDRESS.lower():
                        try:
                            decoded = self.contract.events.Transfer().process_log(log)
                            if decoded['args']['to'] == '0x0000000000000000000000000000000000000000':
                                original_amount += decoded['args']['value'] / 1e18
                        except Exception:
                            pass
                    
                    elif log['address'].lower() == WXTZ_ADDRESS.lower():
                        try:
                            decoded = self.contract.events.Transfer().process_log(log)
                            if decoded['args']['to'] == event['args']['account']:
                                claimed_amount += decoded['args']['value'] / 1e18
                        except Exception:
                            pass
                
                forfeited_amount = original_amount - claimed_amount
                
                data.append({
                    'tx_hash': tx_hash,
                    'block_number': event['blockNumber'],
                    'timestamp': datetime.fromtimestamp(block['timestamp']),
                    'account': event['args']['account'],
                    'lock_timestamp': event['args']['lockTimestamp'],
                    'lock_date': datetime.fromtimestamp(event['args']['lockTimestamp']),
                    'original_amount_xtz': original_amount,
                    'claimed_amount_xtz': claimed_amount,
                    'forfeited_amount_xtz': forfeited_amount,
                    'claim_efficiency': (claimed_amount / original_amount * 100) if original_amount > 0 else 0
                })
                
                # Progress update less frequently for speed
                if (i + 1) % 50 == 0:
                    print(f"  Processed {i + 1}/{len(events)} events")
                
                # Save incrementally every 50 events
                if (i + 1) % 50 == 0:
                    temp_df = pd.DataFrame(data)
                    self.removals_df = temp_df
                    print(f"  💾 Saved {len(temp_df)} events so far...")
                    
            except Exception as e:
                print(f"Error processing event {i}: {e}")
                continue
        
        df = pd.DataFrame(data)
        self.removals_df = df
        print(f"✅ Collected {len(df)} LockRemoved events")
        return df
    
    def save_data(self, locks_df, removals_df):
        """Save data to CSV files"""
        print("\n" + "="*60)
        print("SAVING DATA TO CSV FILES")
        print("="*60)
        
        # Save LockCreated events
        if not locks_df.empty:
            locks_df.to_csv('locks_created.csv', index=False)
            print(f"✅ Saved {len(locks_df)} LockCreated events to locks_created.csv")
        
        # Save LockRemoved events
        if not removals_df.empty:
            removals_df.to_csv('locks_removed.csv', index=False)
            print(f"✅ Saved {len(removals_df)} LockRemoved events to locks_removed.csv")
        
        # Create summary
        print(f"\n📊 DATA SUMMARY:")
        print(f"   Total LockCreated events: {len(locks_df)}")
        print(f"   Total LockRemoved events: {len(removals_df)}")
        print(f"   Active locks (with funds): {len(locks_df[locks_df['is_active']]) if not locks_df.empty else 0}")
        print(f"   Total XTZ in active locks: {locks_df[locks_df['is_active']]['current_amount_xtz'].sum():.2f}" if not locks_df.empty else "0.00")
        print(f"   Total XTZ claimed: {removals_df['claimed_amount_xtz'].sum():.2f}" if not removals_df.empty else "0.00")
        print(f"   Total XTZ forfeited: {removals_df['forfeited_amount_xtz'].sum():.2f}" if not removals_df.empty else "0.00")
        
        # Append a liquidity snapshot for time-series charts
        try:
            if not locks_df.empty:
                locks_dedup = locks_df.drop_duplicates(subset=['account','lock_timestamp'], keep='last')
                active = locks_dedup[locks_dedup['is_active'] == True]
                tvl = active.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum()
                withdrawable = active.get('withdrawable_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if 'withdrawable_now_xtz' in active.columns else 0.0
                remainder = active.get('remainder_loss_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if 'remainder_loss_now_xtz' in active.columns else 0.0
                snapshot = pd.DataFrame([{
                    'timestamp': datetime.now(),
                    'active_locks': len(active),
                    'tvl_locked_xtz': tvl,
                    'withdrawable_now_xtz': withdrawable,
                    'potential_burn_xtz': remainder
                }])
                snap_path = 'liquidity_snapshots.csv'
                header = not os.path.exists(snap_path)
                snapshot.to_csv(snap_path, mode='a', header=header, index=False)
                print(f"🧪 Appended liquidity snapshot to {snap_path}")
        except Exception as e:
            print(f"⚠️  Could not append liquidity snapshot: {e}")
    
    def save_partial_data(self):
        """Save partial data when interrupted"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        print(f"\n💾 Saving partial data...")
        saved_any = False
        
        # Save partial locks data
        if not self.locks_df.empty:
            partial_locks_file = f'locks_created_partial_{timestamp}.csv'
            self.locks_df.to_csv(partial_locks_file, index=False)
            print(f"✅ Saved {len(self.locks_df)} LockCreated events to {partial_locks_file}")
            saved_any = True
        else:
            # Fall back to buffered decoded events if collection was interrupted during log fetching
            buffered_locks_df = self._buffer_to_dataframe('LockCreated')
            if not buffered_locks_df.empty:
                partial_locks_file = f'locks_created_partial_{timestamp}.csv'
                buffered_locks_df.to_csv(partial_locks_file, index=False)
                print(f"✅ Saved {len(buffered_locks_df)} LockCreated events (buffer) to {partial_locks_file}")
                saved_any = True
        
        # Save partial removals data
        if not self.removals_df.empty:
            partial_removals_file = f'locks_removed_partial_{timestamp}.csv'
            self.removals_df.to_csv(partial_removals_file, index=False)
            print(f"✅ Saved {len(self.removals_df)} LockRemoved events to {partial_removals_file}")
            saved_any = True
        else:
            buffered_removals_df = self._buffer_to_dataframe('LockRemoved')
            if not buffered_removals_df.empty:
                partial_removals_file = f'locks_removed_partial_{timestamp}.csv'
                buffered_removals_df.to_csv(partial_removals_file, index=False)
                print(f"✅ Saved {len(buffered_removals_df)} LockRemoved events (buffer) to {partial_removals_file}")
                saved_any = True
        
        if not saved_any:
            print("⚠️  No events decoded yet; nothing to save.")
        
        # Also append a liquidity snapshot if we have any locks buffered or collected
        try:
            candidate_df = None
            if not self.locks_df.empty:
                candidate_df = self.locks_df
            else:
                buffered = self._buffer_to_dataframe('LockCreated', enrich=False)
                if not buffered.empty:
                    candidate_df = buffered
            if candidate_df is not None:
                locks_dedup = candidate_df.drop_duplicates(subset=['account','lock_timestamp'], keep='last')
                active = locks_dedup[locks_dedup['is_active'] == True] if 'is_active' in locks_dedup.columns else pd.DataFrame()
                tvl = active.get('current_amount_xtz', pd.Series(dtype=float)).fillna(0).sum() if not active.empty else 0.0
                withdrawable = active.get('withdrawable_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if not active.empty and 'withdrawable_now_xtz' in active.columns else 0.0
                remainder = active.get('remainder_loss_now_xtz', pd.Series(dtype=float)).fillna(0).sum() if not active.empty and 'remainder_loss_now_xtz' in active.columns else 0.0
                snapshot = pd.DataFrame([{
                    'timestamp': datetime.now(),
                    'active_locks': len(active) if not active.empty else 0,
                    'tvl_locked_xtz': tvl,
                    'withdrawable_now_xtz': withdrawable,
                    'potential_burn_xtz': remainder
                }])
                snap_path = 'liquidity_snapshots.csv'
                header = not os.path.exists(snap_path)
                snapshot.to_csv(snap_path, mode='a', header=header, index=False)
                print(f"🧪 Appended liquidity snapshot to {snap_path}")
        except Exception as e:
            print(f"⚠️  Could not append liquidity snapshot: {e}")

def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    print(f"\n⚠️  Interrupted! Saving partial data...")
    if hasattr(signal_handler, 'collector'):
        signal_handler.collector.save_partial_data()
    sys.exit(0)

def main():
    print("🚀 APPLXTZ DATA COLLECTOR")
    print("="*60)
    print("💡 Press Ctrl+C to save partial data and exit")
    print("="*60)
    
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    collector = DataCollector()
    signal_handler.collector = collector  # Store reference for signal handler
    
    try:
        # Collect LockCreated events
        locks_df = collector.collect_lock_created_events()
        
        # Collect LockRemoved events
        removals_df = collector.collect_lock_removed_events()
        
        # Save data
        collector.save_data(locks_df, removals_df)
        
        print("\n🎉 Data collection complete!")
        print("📁 Files created:")
        print("   - locks_created.csv")
        print("   - locks_removed.csv")
        print("\n📈 Next: Run data_analyzer.py to analyze the data")
        
    except KeyboardInterrupt:
        print(f"\n⚠️  Interrupted! Saving partial data...")
        collector.save_partial_data()
        sys.exit(0)

if __name__ == "__main__":
    main() 