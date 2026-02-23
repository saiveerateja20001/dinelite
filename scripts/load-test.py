#!/usr/bin/env python3
"""
Load Testing Script for ClassyBites
Supports multiple scenarios and generates reports
"""

import time
import json
import argparse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from typing import Dict, List
import statistics

class LoadTester:
    def __init__(self, base_url: str, scenario: str):
        self.base_url = base_url.rstrip('/')
        self.scenario = scenario
        self.results: List[Dict] = []
        self.errors: List[str] = []
        
    def test_menu_items(self) -> bool:
        """Test GET /api/menu/items"""
        try:
            start = time.time()
            response = requests.get(
                f"{self.base_url}/api/menu/items",
                timeout=5
            )
            duration = time.time() - start
            
            self.results.append({
                'endpoint': '/api/menu/items',
                'method': 'GET',
                'status': response.status_code,
                'duration': duration,
                'timestamp': datetime.now().isoformat()
            })
            
            return response.status_code == 200
        except Exception as e:
            self.errors.append(f"GET /api/menu/items: {str(e)}")
            return False
    
    def test_create_order(self) -> bool:
        """Test POST /api/orders"""
        try:
            payload = {
                "customer_name": "Load Test User",
                "items": [
                    {"menu_item_id": 1, "quantity": 2},
                    {"menu_item_id": 2, "quantity": 1}
                ]
            }
            
            start = time.time()
            response = requests.post(
                f"{self.base_url}/api/orders",
                json=payload,
                timeout=5
            )
            duration = time.time() - start
            
            self.results.append({
                'endpoint': '/api/orders',
                'method': 'POST',
                'status': response.status_code,
                'duration': duration,
                'timestamp': datetime.now().isoformat()
            })
            
            return response.status_code in [200, 201]
        except Exception as e:
            self.errors.append(f"POST /api/orders: {str(e)}")
            return False
    
    def test_health_check(self) -> bool:
        """Test GET /health"""
        try:
            start = time.time()
            response = requests.get(
                f"{self.base_url}/health",
                timeout=5
            )
            duration = time.time() - start
            
            self.results.append({
                'endpoint': '/health',
                'method': 'GET',
                'status': response.status_code,
                'duration': duration,
                'timestamp': datetime.now().isoformat()
            })
            
            return response.status_code == 200
        except Exception as e:
            self.errors.append(f"GET /health: {str(e)}")
            return False
    
    def ramp_up_test(self, max_workers: int = 50, duration: int = 300):
        """
        Gradually increase load
        Duration: 5 minutes
        Max workers: 50 (equivalent to ~50 concurrent users)
        """
        print(f"\n🔥 Starting Ramp-Up Test (max {max_workers} concurrent users, {duration}s)")
        print("=" * 70)
        
        start_time = time.time()
        workers_list = [10, 20, 30, 40, 50]
        
        for current_workers in workers_list:
            elapsed = time.time() - start_time
            if elapsed > duration:
                break
            
            print(f"\n📈 Increasing to {current_workers} concurrent users...")
            self._run_concurrent_requests(current_workers, 30)  # 30 seconds per level
            
            avg_duration = statistics.mean([r['duration'] for r in self.results[-30:]])
            error_rate = len([e for e in self.errors]) / len(self.results) * 100
            print(f"   Avg response time: {avg_duration*1000:.1f}ms")
            print(f"   Error rate: {error_rate:.1f}%")
    
    def sustained_load_test(self, workers: int = 30, duration: int = 600):
        """
        Maintain constant load
        Duration: 10 minutes
        Workers: 30 concurrent
        """
        print(f"\n📊 Starting Sustained Load Test ({workers} concurrent users, {duration}s)")
        print("=" * 70)
        
        start_time = time.time()
        
        while time.time() - start_time < duration:
            self._run_concurrent_requests(workers, 60)
            
            elapsed = time.time() - start_time
            avg_duration = statistics.mean([r['duration'] for r in self.results[-60:]])
            error_rate = sum(1 for e in self.errors) / len(self.results) * 100
            
            print(f"\n⏱️  {elapsed:.0f}s elapsed")
            print(f"   Avg response time: {avg_duration*1000:.1f}ms")
            print(f"   Total requests: {len(self.results)}")
            print(f"   Error rate: {error_rate:.1f}%")
    
    def spike_test(self, baseline: int = 10, spike: int = 100, spike_duration: int = 30):
        """
        Sudden surge of traffic
        Baseline: 10 users
        Spike: 100 users for 30s
        """
        print(f"\n⚡ Starting Spike Test ({baseline} baseline → {spike} spike)")
        print("=" * 70)
        
        # Baseline
        print(f"\n🔄 Baseline phase: {baseline} users for 60s")
        self._run_concurrent_requests(baseline, 60)
        
        # Spike
        print(f"\n🔥 Spike phase: {spike} users for {spike_duration}s")
        start = time.time()
        while time.time() - start < spike_duration:
            self._run_concurrent_requests(spike, 1)
        
        # Cool down
        print(f"\n❄️  Cool down phase: {baseline} users")
        self._run_concurrent_requests(baseline, 60)
    
    def _run_concurrent_requests(self, num_workers: int, duration: int):
        """Run requests concurrently"""
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = []
            start_time = time.time()
            
            while time.time() - start_time < duration:
                futures.append(executor.submit(self.test_menu_items))
                futures.append(executor.submit(self.test_create_order))
            
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    self.errors.append(str(e))
    
    def generate_report(self):
        """Generate and print load test report"""
        if not self.results:
            print("\n❌ No results to report")
            return
        
        durations = [r['duration'] for r in self.results]
        
        print("\n" + "=" * 70)
        print("📊 LOAD TEST REPORT")
        print("=" * 70)
        print(f"Scenario: {self.scenario}")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"Total requests: {len(self.results)}")
        print(f"Total errors: {len(self.errors)}")
        print(f"Error rate: {len(self.errors)/len(self.results)*100:.2f}%")
        print()
        print("Response Time Statistics (ms):")
        print(f"  Min:       {min(durations)*1000:>8.1f}")
        print(f"  Avg:       {statistics.mean(durations)*1000:>8.1f}")
        print(f"  Median:    {statistics.median(durations)*1000:>8.1f}")
        print(f"  95th%:     {sorted(durations)[int(len(durations)*0.95)]*1000:>8.1f}")
        print(f"  99th%:     {sorted(durations)[int(len(durations)*0.99)]*1000:>8.1f}")
        print(f"  Max:       {max(durations)*1000:>8.1f}")
        print(f"  StdDev:    {statistics.stdev(durations)*1000:>8.1f}")
        print()
        print("Requests per second (RPS):")
        duration_total = max([r['timestamp'] for r in self.results]) != min([r['timestamp'] for r in self.results])
        if duration_total:
            print(f"  RPS: {len(self.results) / (max([r['duration'] for r in self.results])*len(self.results)):.1f}")
        
        if self.errors:
            print("\nErrors:")
            for error in self.errors[:5]:
                print(f"  - {error}")
            if len(self.errors) > 5:
                print(f"  ... and {len(self.errors) - 5} more")
        
        # Save report to JSON
        report = {
            'scenario': self.scenario,
            'timestamp': datetime.now().isoformat(),
            'total_requests': len(self.results),
            'total_errors': len(self.errors),
            'error_rate': len(self.errors) / len(self.results) * 100,
            'response_times': {
                'min': min(durations),
                'avg': statistics.mean(durations),
                'median': statistics.median(durations),
                'p95': sorted(durations)[int(len(durations)*0.95)],
                'p99': sorted(durations)[int(len(durations)*0.99)],
                'max': max(durations),
                'stddev': statistics.stdev(durations)
            }
        }
        
        with open(f'load-test-{self.scenario}-{datetime.now().strftime("%Y%m%d-%H%M%S")}.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✅ Report saved to JSON file")

def main():
    parser = argparse.ArgumentParser(description='Load testing for ClassyBites')
    parser.add_argument('--url', default='http://localhost:8080', help='Base URL')
    parser.add_argument('--scenario', choices=['ramp-up', 'sustained', 'spike'], 
                        default='ramp-up', help='Test scenario')
    parser.add_argument('--workers', type=int, default=50, help='Max concurrent workers')
    parser.add_argument('--duration', type=int, default=300, help='Test duration in seconds')
    
    args = parser.parse_args()
    
    tester = LoadTester(args.url, args.scenario)
    
    try:
        if args.scenario == 'ramp-up':
            tester.ramp_up_test(args.workers, args.duration)
        elif args.scenario == 'sustained':
            tester.sustained_load_test(args.workers, args.duration)
        elif args.scenario == 'spike':
            tester.spike_test()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    finally:
        tester.generate_report()

if __name__ == '__main__':
    main()
