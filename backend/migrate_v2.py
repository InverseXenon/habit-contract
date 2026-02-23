import sqlite3
import os

db_path = os.path.join(os.getcwd(), "instance", "habit_contracts.db")
print(f"Connecting to {db_path}...")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    print("Migrating habit_logs...")
    # Add proof_text
    try:
        cursor.execute("ALTER TABLE habit_logs ADD COLUMN proof_text TEXT")
        print("Added proof_text to habit_logs.")
    except sqlite3.OperationalError:
        print("proof_text already exists.")

    # Add proof_image_url
    try:
        cursor.execute("ALTER TABLE habit_logs ADD COLUMN proof_image_url VARCHAR(500)")
        print("Added proof_image_url to habit_logs.")
    except sqlite3.OperationalError:
        print("proof_image_url already exists.")

    # Add verification_status
    try:
        cursor.execute("ALTER TABLE habit_logs ADD COLUMN verification_status VARCHAR(20) DEFAULT 'pending'")
        print("Added verification_status to habit_logs.")
    except sqlite3.OperationalError:
        print("verification_status already exists.")

    # Add admin_comment
    try:
        cursor.execute("ALTER TABLE habit_logs ADD COLUMN admin_comment TEXT")
        print("Added admin_comment to habit_logs.")
    except sqlite3.OperationalError:
        print("admin_comment already exists.")

    print("\nMigrating habit_contracts...")
    # Add stripe_session_id
    try:
        cursor.execute("ALTER TABLE habit_contracts ADD COLUMN stripe_session_id VARCHAR(255)")
        print("Added stripe_session_id to habit_contracts.")
    except sqlite3.OperationalError:
        print("stripe_session_id already exists.")

    # Add stripe_payment_intent_id
    try:
        cursor.execute("ALTER TABLE habit_contracts ADD COLUMN stripe_payment_intent_id VARCHAR(255)")
        print("Added stripe_payment_intent_id to habit_contracts.")
    except sqlite3.OperationalError:
        print("stripe_payment_intent_id already exists.")

    conn.commit()
    print("\nMigration successful.")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
