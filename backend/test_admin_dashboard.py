"""
Test Admin Dashboard Stats Endpoint
Kiểm tra endpoint /api/admin/stats/dashboard
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_admin_dashboard():
    """Test admin dashboard stats endpoint"""
    
    print("=" * 60)
    print("TEST ADMIN DASHBOARD STATS")
    print("=" * 60)
    
    # Step 1: Login as admin
    print("\n1. Login as admin...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "adnosnghia211004@gmail.com",
            "password": "AdnosNghia2004@"
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(login_response.text)
        return
    
    token = login_response.json()["access_token"]
    print("✅ Login successful")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    # Step 2: Get dashboard stats
    print("\n2. Getting dashboard stats...")
    stats_response = requests.get(
        f"{BASE_URL}/api/admin/stats/dashboard",
        headers=headers
    )
    
    if stats_response.status_code != 200:
        print(f"❌ Failed to get stats: {stats_response.status_code}")
        print(stats_response.text)
        return
    
    stats = stats_response.json()
    print("✅ Dashboard stats retrieved successfully")
    
    # Step 3: Display stats
    print("\n" + "=" * 60)
    print("DASHBOARD STATISTICS")
    print("=" * 60)
    
    print(f"\n📊 Contract Summary:")
    print(f"  • Total Contracts: {stats['total_contracts']}")
    print(f"  • Today: {stats['contracts_today']}")
    print(f"  • This Week: {stats['contracts_this_week']}")
    print(f"  • This Month: {stats['contracts_this_month']}")
    
    print(f"\n⚠️  Risk Distribution:")
    risk_dist = stats['risk_distribution']
    total_clauses = risk_dist['low'] + risk_dist['medium'] + risk_dist['high']
    print(f"  • Low: {risk_dist['low']} ({risk_dist['low']/total_clauses*100:.1f}%)" if total_clauses > 0 else "  • Low: 0 (0%)")
    print(f"  • Medium: {risk_dist['medium']} ({risk_dist['medium']/total_clauses*100:.1f}%)" if total_clauses > 0 else "  • Medium: 0 (0%)")
    print(f"  • High: {risk_dist['high']} ({risk_dist['high']/total_clauses*100:.1f}%)" if total_clauses > 0 else "  • High: 0 (0%)")
    print(f"  • Total Clauses: {total_clauses}")
    
    print(f"\n⏱️  Performance:")
    avg_time = stats['avg_processing_time']
    print(f"  • Average Processing Time: {avg_time:.1f}s ({avg_time/60:.1f} minutes)")
    
    print(f"\n🔝 Top {len(stats['top_risk_clauses'])} High-Risk Clauses:")
    for i, clause in enumerate(stats['top_risk_clauses'][:5], 1):
        print(f"  {i}. {clause['title']}")
        print(f"     Risk Score: {clause['risk_score']:.2f} | Category: {clause.get('category', 'N/A')}")
        print(f"     Preview: {clause['content_preview'][:80]}...")
    
    print(f"\n📈 Contracts by Day (Last 7 Days):")
    for day_data in stats['contracts_by_day']:
        date = datetime.strptime(day_data['date'], '%Y-%m-%d').strftime('%a, %d %b')
        count = day_data['count']
        bar = '█' * count if count > 0 else ''
        print(f"  {date}: {bar} ({count})")
    
    # Step 4: Save to JSON
    print("\n4. Saving stats to file...")
    with open('admin_dashboard_stats.json', 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    print("✅ Stats saved to admin_dashboard_stats.json")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_admin_dashboard()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
