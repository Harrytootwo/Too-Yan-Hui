# SmartTutor Pro (Full-Stack Dual-Role Application)

SmartTutor Pro is a complete Python Flask & SQLite web application featuring dedicated perspectives (POVs) for **Students** and **Teachers/Tutors**, plus full account deletion support.

## Key Features
1. **Teacher / Tutor POV (`/dashboard`)**:
   - Dedicated Teacher Portal showing incoming student bookings, student details, and focus notes.
   - Update appointment statuses (**Complete** or **Cancel**).
2. **Student POV (`/dashboard`)**:
   - Browse and filter tutors by subject.
   - Book live tutoring slots with custom focus notes.
   - Manage and cancel personal bookings (`/my_bookings`).
3. **Account Management & Deletion (`/my_profile`)**:
   - Both students and tutors can update their profile or permanently delete their account and associated data via the **Delete My Account** button.
4. **Database Inspection (`check_accounts.py`)**:
   - Run `python check_accounts.py` anytime to view all users, tutors, and bookings in `smarttutor.db`.

## Quick Start
1. Install dependencies:
   ```bash
   pip install flask werkzeug
   ```
2. Run the application:
   ```bash
   python app.py
   ```
3. Open `http://127.0.0.1:5000` in your browser.
   - **Demo Teacher Account**: `turing@smarttutor.com` / `password123`
   - **Demo Student Account**: `alex@smarttutor.com` / `password123`
