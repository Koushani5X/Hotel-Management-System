
# Project Scope

**Project Title:** Intelligent Hotel Management & Analytics System

## 1. Project Overview

This project is a desktop-based hotel management and analytics application developed using Python, PySide6 and SQLite.

The first runnable release builds upon the original Python/MySQL hotel-management concept by introducing a graphical desktop interface and a local database implementation. This allows the application to be tested and demonstrated without requiring a separate database server.

## 2. Current Release Scope

The current version includes:

- Guest and room management.
- Reservation management with date-overlap and room-capacity validation.
- Guest check-in and check-out operations.
- Payment recording and invoice summaries.
- Dashboard and hotel analytics.
- Database-based Smart Hotel Assistant.
- Rule-based Intelligent Room Finder.
- CSV data export.

## 3. Technical Implementation

| Component | Technology |
|---|---|
| Programming Language | Python |
| Desktop Interface | PySide6 |
| Database | SQLite |
| Data Query Language | SQL |
| Data Export | CSV |

## 4. Database Approach

The application uses a local SQLite database with seeded demonstration data. This avoids the need to configure or maintain a separate database server for the current release.

## 5. Current Limitations

- The Smart Hotel Assistant uses deterministic database queries, not a live generative AI API.
- The Room Finder uses rule-based matching, not a trained machine-learning model.
- The current application is a local desktop demonstration and is not configured for production deployment.

## 6. Original Project & Security Note

The original `hotelmngm.py` file is not included in this release because it contained a hardcoded database password.

Keep the original file privately. If the password was real or had been shared, change it before using the database credentials again.
