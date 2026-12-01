# Fitness Center Management System

A desktop app for managing a small gym, built with Python, Tkinter and SQLite.
Introduction to Information Systems course project.

## Features

- Staff login with two roles: manager and receptionist
- Member management: add, search, suspend and activate members
- Packages and subscriptions: Monthly, 3 Months and Yearly plans
- Payments: one payment per subscription
- Daily check-in: attendance is blocked unless the member is active and paid
- Dashboard with live numbers (active members, check-ins today, revenue, expiring soon)
- Reports: revenue summary, revenue by package and a 14-day attendance chart
- Light and dark mode with a toggle button, and the choice is remembered

## Tech

- Python 3
- Tkinter for the interface
- SQLite for the database
- No external libraries, everything is from the Python standard library

## How to run

1. Make sure Python 3 is installed.
2. Fill the database with demo data:

   ```
   python seed_data.py
   ```

3. Start the app:

   ```
   python main.py
   ```

### Demo logins

| Username | Password | Role |
|---|---|---|
| admin | admin123 | manager (all screens, including reports) |
| reception | reception123 | receptionist (no reports tab) |

## Project structure

```
main.py            starts the app
seed_data.py       fills the database with demo data
gui/               the screens: login, main window, dashboard, billing, theme
services/          the logic: members, subscriptions, billing, reports, auth
database/          connection and schema
settings.txt       remembers the light/dark choice (created on first use)
fitness_center.db  the database file (created by seed_data.py)
```

## Business rules

- Money is stored in piastres (100 piastres = 1 EGP)
- A subscription has at most one payment
- Attendance is recorded once per member per day
- Subscription status (Active / Expired) is computed from the dates, never stored
- Check-in is blocked when the member is suspended, unpaid or expired

## Team

| Name | Section | Edu ID |
|---|---|---|
| Hossam Hassan El Shenawy | 1 | 25101484 |
| Khaled Ali Abdullah Abdelhamid | 4 | 25101455 |
| Ahmed Mohamed Bahiry | 1 | 25101368 |
| Mahmoud Ehab Abdel Fattah | 2 | 25101472 |
| Sherif Magdy Mohamed | 4 | 25102529 |
