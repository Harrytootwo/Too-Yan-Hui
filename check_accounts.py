import sqlite3

def check_users():
    conn = sqlite3.connect('smarttutor.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    print("--- Registered Users ---")
    users = cursor.execute('SELECT id, username, email, role FROM users').fetchall()
    if not users:
        print("No users found.")
    for u in users:
        print(f"ID: {u['id']} | Username: {u['username']} | Email: {u['email']} | Role: {u['role']}")
        
    print("\n--- Tutors ---")
    tutors = cursor.execute('SELECT id, user_id, name, subject, rate FROM tutors').fetchall()
    for t in tutors:
        print(f"ID: {t['id']} | User ID: {t['user_id']} | Name: {t['name']} | Subject: {t['subject']} | Rate: ${t['rate']}/hr")
        
    print("\n--- Bookings ---")
    bookings = cursor.execute('SELECT id, user_id, tutor_id, date, time, status FROM bookings').fetchall()
    if not bookings:
        print("No bookings found.")
    for b in bookings:
        print(f"Booking ID: {b['id']} | Student ID: {b['user_id']} | Tutor ID: {b['tutor_id']} | Date: {b['date']} {b['time']} | Status: {b['status']}")
        
    conn.close()

if __name__ == '__main__':
    check_users()
