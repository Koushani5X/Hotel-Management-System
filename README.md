
# 🏨 Intelligent Hotel Management & Analytics System

A Python-based desktop application designed to simplify hotel operations through an integrated management and analytics system. The project combines **PySide6** for the graphical interface and **SQLite** for local data storage.

The application provides a centralized workspace for managing guests, rooms, reservations, check-ins, check-outs, payments and basic hotel analytics.

---

## ✨ Project Highlights

- **Centralized Management:** Manage essential hotel operations from one desktop application.
- **Interactive Dashboard:** View operational summaries and recent reservation information.
- **Smart Room Finder:** Find suitable rooms based on budget, guest capacity and room category.
- **Operational Analytics:** Review payment revenue and room-category booking performance.
- **Database Assistant:** Retrieve answers to common operational questions using stored hotel data.
- **Local Database:** Store and manage application data using SQLite.

## 🚀 Key Features

### 📊 Dashboard
- Operational summary cards.
- Overview of recent reservations.
- Quick access to major application modules.

### 👥 Guest Management
- Add, edit, search and delete guest records.
- Maintain guest information in one place.

### 🛏️ Room Management
- Add and edit room details.
- Deactivate rooms when they are unavailable.
- View today's room occupancy.

### 📅 Reservation Management
- Create and manage room reservations.
- Validate date overlaps and room capacity.
- Track reservation details.

### 🔑 Check-in & Check-out
- Manage guest check-in and check-out status.
- Maintain reservation status throughout the stay.

### 💳 Payment Management
- Record payments against reservations.
- View booking payment summaries.
- Generate a demo invoice summary.

### 📈 Hotel Analytics
- Review payment revenue.
- Analyse bookings by room category.
- Export guest and reservation records as CSV files.

### 🤖 Smart Hotel Assistant
- Answer common operational questions using database queries.
- Retrieve information from the application's stored records.
- Does not require an external AI API key.

### 🧠 Intelligent Room Finder
- Rank available rooms according to budget, guest capacity and category.
- Provide transparent, rule-based room recommendations.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| PySide6 | Desktop graphical user interface |
| SQLite | Local database management |
| SQL | Database queries and operations |
| CSV | Data export |

## 📁 Project Structure

```text
Hotel-Management-System/
│
├── hotel_app/
│   └── main.py
│
├── data/
│   └── hotel_demo.db
│
├── .gitignore
├── PROJECT_SCOPE.md
├── README.md
├── requirements.txt
├── run_mac_linux.sh
└── run_windows.bat
```

*The project may contain additional application files depending on the current implementation.*

## 💻 Getting Started

### System Requirements

- Python 3.10 or newer
- Windows, macOS or Linux
- Internet connection for the initial dependency installation

### ▶️ Run on Windows

1. Download or clone the repository.
2. Extract the project folder if downloaded as a ZIP.
3. Open the extracted project directory.
4. Double-click `run_windows.bat`.
5. Allow the required dependencies to install on the first launch.

### ▶️ Run on macOS / Linux

1. Open a terminal in the project directory.
2. Run the following command:

```bash
bash run_mac_linux.sh
```

The application will launch after the required dependencies are available.

## 🗄️ Database & Sample Data

The application uses a local SQLite database stored in:

```text
data/hotel_demo.db
```

The database supports the application's guest, room, reservation and payment records.

Sample data is generated relative to the date of the first application launch.

**Resetting demo data:** Close the application and delete `data/hotel_demo.db`. The database will be recreated when the application is launched again.

## 🔍 Current Implementation

The current version is a local desktop demonstration of the hotel management workflow.

- The Smart Hotel Assistant uses deterministic database queries rather than a live generative AI service.
- The Room Finder uses rule-based matching rather than a trained machine-learning model.
- No login is required in the current demo version.
- All displayed prices are in Indian Rupees (INR).
- The invoice is a demonstration/pro-forma summary and is not a GST-compliant tax invoice.

## 🔐 Security & Production Considerations

This project is intended for demonstration and educational purposes. Before deployment in a real hotel environment, additional measures would be required, including:

- User authentication and role-based access control.
- Secure handling of sensitive guest information.
- Database backup and recovery mechanisms.
- Activity logging and audit trails.
- Production deployment and configuration management.

## 🧪 Testing

The application can be tested using its sample records and local database.

Suggested checks include:

- Adding and updating guest information.
- Creating reservations and checking date-overlap validation.
- Performing check-in and check-out operations.
- Recording payments and reviewing invoice summaries.
- Checking dashboard and analytics results.
- Exporting guest and reservation records to CSV.

---

## 📌 Project Status

**Current Version:** Local Desktop Demo

The repository contains the current runnable desktop implementation and its supporting project files.
