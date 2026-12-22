# Intelligent Hotel Management & Analytics System

A runnable desktop demo built with Python, PySide6 and SQLite. The application creates its local database automatically and inserts sample guests, rooms, reservations and payments on first launch.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP.
3. Double-click `run_windows.bat` (internet is required the first time to install PySide6).

## Run on macOS / Linux
Run `bash run_mac_linux.sh` from the extracted folder.

## Included modules
- Overview dashboard with operational summary cards and recent reservations
- Guest directory: add, edit, search and delete
- Room inventory: add, edit, deactivate rooms and view today's occupancy
- Reservations: create bookings with date-overlap and room-capacity checks
- Check-in and check-out status workflow
- Payment recording and booking invoice summary
- Analytics: payment revenue and room-category booking performance
- Smart database assistant for common operational questions
- Room finder that ranks matching available rooms by budget, guest capacity and category
- CSV export for guest and reservation tables

## Demo login
No login is required in this local demo version. It opens directly into the manager workspace.

## Sample data
The first launch creates `data/hotel_demo.db`. Sample dates are generated relative to the day the app is first launched. To reset all demo data, close the app and delete `data/hotel_demo.db`; it will be recreated on the next launch.

## Notes
- All prices are in Indian Rupees (INR).
- The Smart Assistant uses deterministic database queries; it does not invent answers or require an API key.
- The room finder uses transparent rule-based matching, not a trained machine-learning model.
- The invoice is a demo/pro-forma summary, not a GST-compliant tax invoice.
- This is a local demo project, not yet a production hotel deployment. Production use would require authentication, backups, role permissions, stronger audit controls and deployment configuration.
