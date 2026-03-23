"""
Script to check current rules in database
"""
import psycopg2
from psycopg2.extras import RealDictCursor

# Database connection
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="lawvn",
    user="postgres",
    password="1"
)

cursor = conn.cursor(cursor_factory=RealDictCursor)

# Get all rules
cursor.execute("""
    SELECT 
        rule_id,
        rule_name,
        rule_type,
        category,
        severity,
        is_active,
        is_system_rule,
        created_at
    FROM rules
    ORDER BY created_at DESC
""")

rules = cursor.fetchall()

print(f"\n{'='*80}")
print(f"TOTAL RULES: {len(rules)}")
print(f"{'='*80}\n")

if len(rules) == 0:
    print("❌ NO RULES FOUND IN DATABASE!")
    print("\nYou need to run the migration script first:")
    print("  python backend/migrate_rules_simple.py")
else:
    for i, rule in enumerate(rules, 1):
        print(f"{i}. {rule['rule_id']}")
        print(f"   Name: {rule['rule_name']}")
        print(f"   Type: {rule['rule_type']} | Category: {rule['category']} | Severity: {rule['severity']}")
        print(f"   Active: {'✅' if rule['is_active'] else '❌'} | System: {'🔒' if rule['is_system_rule'] else '🔓'}")
        print(f"   Created: {rule['created_at']}")
        print()

# Get statistics
cursor.execute("""
    SELECT 
        COUNT(*) as total,
        COUNT(*) FILTER (WHERE is_active = true) as active,
        COUNT(*) FILTER (WHERE is_system_rule = true) as system_rules,
        COUNT(*) FILTER (WHERE severity = 'critical') as critical,
        COUNT(*) FILTER (WHERE severity = 'high') as high
    FROM rules
""")

stats = cursor.fetchone()

print(f"{'='*80}")
print("STATISTICS:")
print(f"  Total: {stats['total']}")
print(f"  Active: {stats['active']}")
print(f"  System Rules: {stats['system_rules']}")
print(f"  Critical: {stats['critical']}")
print(f"  High: {stats['high']}")
print(f"{'='*80}\n")

cursor.close()
conn.close()
