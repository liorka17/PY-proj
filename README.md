# Resell OS  Sneaker & Streetwear Resell Management System

## Overview

Resell OS is a desktop business simulation and management system built with Python and CustomTkinter.

The application simulates a sneaker and streetwear resell business and allows the user to manage:

- Inventory
- Automated daily sales
- Financial tracking
- Analytics and charts
- Excel import/export
- Daily report bundles
- Upgrade and ad campaign effects
- Event-based notifications

The system is designed as a full local desktop application without using an external database.
All data is stored in structured CSV files inside the project.


## Application Flow

When the application starts:

1. A Tutorial Screen appears.
2. The screen greets the lecturer (Liz) and explains the system.
3. The "Confirm & Continue" button becomes active only after 10 seconds.
4. Only after confirmation, the main system becomes accessible.

This ensures controlled entry and structured presentation of the project.


## Core Features

### 1. Dashboard

Displays key business metrics:

- Current Day
- Cash Balance
- Last Profit
- Total Revenue

Includes an auto-sell mechanism via the "Next Day" button.

Each time "Next Day" is pressed:

- Inventory is auto-sold based on demand logic
- Expenses are deducted
- Profit is calculated
- Cash is updated
- Daily summary is saved


### 2. Inventory Management

Users can:

- Add new inventory items
- Edit existing items
- View all items in a modern table

Each inventory item includes:

- Brand
- Model
- Size
- Condition
- Quantity
- Buy Cost
- Target Price
- Listed Price
- Platform
- Status

All data is stored in inventory.csv.


### 3. Sales System

Sales are generated automatically during "Next Day".

Each sale records:

- Sale ID
- Day
- Item ID
- Quantity sold
- Sell price
- Fees
- Shipping cost
- Status

All data is stored in sales.csv.


### 4. Analytics

The system generates 3 main charts:

- Daily Profit Over Time
- Expense Breakdown
- Top Selling Items

Charts are:

- Saved as PNG files
- Displayed inside the application
- Generated using matplotlib in headless mode


### 5. Operations

Includes:

- Excel export
- Excel import
- Daily report bundle generation

The daily report bundle includes:

- CSV summary
- Text summary file
- 3 analytics charts
- Organized inside /reports


### 6. Event System

The system uses a simple EventBus architecture.

When a purchase occurs:

- A toast notification appears inside the app
- If plyer is installed, a Windows notification appears


## Technologies Used

- Python 3.11+
- CustomTkinter
- Tkinter + ttk (Treeview)
- Pandas
- Matplotlib
- Pillow
- Openpyxl
- Plyer (optional)


## Project Structure (High Level)

app/
main.py
ui/
views/
services/
storage/
models/
data/
exports/
reports/

Data is stored locally inside:

app/data/


## How to Run Locally (PyCharm Only)

### Step 1 – Open Project

1. Open PyCharm
2. Click "Open"
3. Select the project folder

### Step 2 – Create Virtual Environment

Inside PyCharm:

1. Go to:
   File → Settings → Project → Python Interpreter
2. Click "Add Interpreter"
3. Choose "Virtual Environment"
4. Create a new one

### Step 3 – Install Dependencies

Inside PyCharm Terminal:

pip install customtkinter
pip install pandas
pip install matplotlib
pip install pillow
pip install openpyxl
pip install plyer

### Step 4 – Run the Application

Run:

app/main.py

The Tutorial screen will appear first.
After 10 seconds, press "Confirm & Continue".


## Data Storage

All business data is saved automatically in:

app/data/

Files include:

- inventory.csv
- sales.csv
- expenses.csv
- daily_summary.csv
- upgrades.csv
- ads.csv

No external database is required.


## Business Logic Summary

Each "Next Day":

- Active inventory is checked
- Demand is calculated
- Items are sold automatically
- Fees and shipping are deducted
- Fixed daily expenses are applied
- Profit is calculated
- Cash balance is updated
- Daily summary is recorded

The logic is handled by:

BusinessEngine


## Design Principles

- MVC-inspired architecture
- Event-driven notifications
- Service layer separation
- CSV-based persistence
- Modular UI components
- Headless chart generation


## Purpose of This Project

This system demonstrates:

- Desktop GUI development
- Business simulation logic
- Data persistence
- Analytics generation
- Modular architecture
- Event-based design
- Controlled user flow


## Important Notes

The application is fully local.
No internet connection is required.
All generated files (reports, charts, exports) are stored locally.
The system is designed for academic demonstration purposes.

