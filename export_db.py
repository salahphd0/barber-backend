import os
import psycopg2

DATABASE_URL = "postgresql://neondb_owner:npg_8eYonIiw6yPA@ep-rapid-scene-b1zsasfr.c-5.eu-central-1.aws.neon.tech/neondb?sslmode=require"

def export_database():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()

    # جلب جميع الجداول في الـ public schema
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
    """)
    tables = [row[0] for row in cur.fetchall()]

    with open("backup.sql", "w", encoding="utf-8") as f:
        f.write("-- Database Backup\n\n")

        for table in tables:
            f.write(f"-- Data for table: {table}\n")
            cur.execute(f"SELECT * FROM {table};")
            rows = cur.fetchall()
            
            # جلب أسماء الأعمدة
            col_names = [desc[0] for desc in cur.description]
            cols_formatted = ", ".join(f'"{col}"' for col in col_names)

            for row in rows:
                values = []
                for val in row:
                    if val is None:
                        values.append("NULL")
                    elif isinstance(val, (int, float)):
                        values.append(str(val))
                    elif isinstance(val, bool):
                        values.append("TRUE" if val else "FALSE")
                    else:
                        safe_val = str(val).replace("'", "''")
                        values.append(f"'{safe_val}'")
                
                val_str = ", ".join(values)
                f.write(f"INSERT INTO {table} ({cols_formatted}) VALUES ({val_str});\n")
            f.write("\n")

    cur.close()
    conn.close()
    print("Export completed successfully: backup.sql")

if __name__ == "__main__":
    export_database()