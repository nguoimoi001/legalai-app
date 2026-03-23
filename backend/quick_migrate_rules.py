"""
Quick migration for dynamic rules - simplified version
"""

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def run_migration():
    conn = psycopg2.connect(
        host="localhost",
        port="5432",
        database="lawvn",
        user="postgres",
        password="1"
    )
    
    try:
        cursor = conn.cursor()
        
        print("🚀 Creating tables...")
        
        # Drop existing
        cursor.execute("DROP TABLE IF EXISTS rule_audit_logs CASCADE")
        cursor.execute("DROP TABLE IF EXISTS rule_parameters CASCADE")
        cursor.execute("DROP TABLE IF EXISTS rules CASCADE")
        
        # Create rules table
        cursor.execute("""
            CREATE TABLE rules (
                rule_id VARCHAR(50) PRIMARY KEY,
                rule_name VARCHAR(200) NOT NULL,
                rule_type VARCHAR(50) NOT NULL,
                category VARCHAR(50) NOT NULL,
                severity VARCHAR(20) NOT NULL,
                issue_category VARCHAR(50) NOT NULL,
                condition_type VARCHAR(50) NOT NULL,
                condition_config JSONB NOT NULL,
                message_template TEXT NOT NULL,
                legal_reference TEXT,
                recommendation_template TEXT,
                is_active BOOLEAN DEFAULT true,
                is_system_rule BOOLEAN DEFAULT false,
                created_by VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_by VARCHAR(50),
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                execution_order INTEGER DEFAULT 100,
                description TEXT
            )
        """)
        
        # Create parameters table
        cursor.execute("""
            CREATE TABLE rule_parameters (
                param_id SERIAL PRIMARY KEY,
                param_name VARCHAR(100) NOT NULL UNIQUE,
                param_type VARCHAR(50) NOT NULL,
                param_value JSONB NOT NULL,
                description TEXT,
                updated_by VARCHAR(50),
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                validation_rules JSONB
            )
        """)
        
        # Create audit logs table
        cursor.execute("""
            CREATE TABLE rule_audit_logs (
                log_id SERIAL PRIMARY KEY,
                rule_id VARCHAR(50),
                action VARCHAR(50) NOT NULL,
                changed_by VARCHAR(50),
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                old_value JSONB,
                new_value JSONB,
                change_reason TEXT
            )
        """)
        
        print("✅ Tables created")
        
        # Insert parameters
        print("📝 Inserting parameters...")
        cursor.execute("""
            INSERT INTO rule_parameters (param_name, param_type, param_value, description)
            VALUES 
            ('minimum_wage', 'json', '{"I": 4680000, "II": 4160000, "III": 3640000, "IV": 3250000}', 'Mức lương tối thiểu theo vùng'),
            ('max_working_hours_per_week', 'number', '48', 'Giờ làm việc tối đa/tuần'),
            ('max_working_hours_per_day', 'number', '8', 'Giờ làm việc bình thường/ngày')
        """)
        
        print("✅ Parameters inserted")
        
        # Insert 1 sample rule for testing
        print("📝 Inserting sample rule...")
        cursor.execute("""
            INSERT INTO rules (
                rule_id, rule_name, rule_type, category, severity, issue_category,
                condition_type, condition_config, message_template, legal_reference,
                recommendation_template, is_active, is_system_rule, execution_order, description
            ) VALUES (
                'SAL001',
                'Lương tối thiểu theo vùng',
                'validation',
                'salary',
                'critical',
                'legal_violation',
                'numeric_compare',
                '{"extract_pattern": "lương.*?(\\\\d[\\\\d,\\\\.]*)", "compare_operator": ">=", "threshold_param": "minimum_wage", "context_dependent": true, "context_key": "region"}',
                'Lương {extracted_value}đ thấp hơn mức tối thiểu vùng {region} ({threshold_value}đ)',
                'Nghị định 38/2022/NĐ-CP - Điều 3',
                'Điều chỉnh lương lên tối thiểu {threshold_value}đ',
                true,
                true,
                1,
                'Kiểm tra lương tối thiểu theo vùng'
            )
        """)
        
        print("✅ Sample rule inserted")
        
        conn.commit()
        
        # Verify
        cursor.execute("SELECT COUNT(*) FROM rules")
        rule_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM rule_parameters")
        param_count = cursor.fetchone()[0]
        
        print(f"\n✅ Migration completed!")
        print(f"📊 Rules: {rule_count}")
        print(f"⚙️  Parameters: {param_count}")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Migration failed: {e}")
        raise
    
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    run_migration()
