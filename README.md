# College Placement Management System

A web-based College Placement Management System built with Python, Flask, SQLite, HTML, and CSS.

## Overview

This project automates and simplifies placement activities by providing a centralized platform for managing student information, job postings, and applications.

## Key Features

- Student registration and login
- Admin dashboard for managing job postings
- Job listing and management
- Application tracking system
- Secure authentication for students and admin

## Technology Stack

- Python
- Flask
- SQLite
- HTML
- CSS

## Run Locally

1. Open a terminal in the project folder.
2. Install Flask if it is not already installed:
   ```bash
   pip install flask
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.

## User Flows

### Student Flow

1. Open `http://127.0.0.1:5000`.
2. Click Register and create a student account.
3. Log in with your student email and password.
4. View available jobs on the student dashboard.

### Admin Flow

1. Open `http://127.0.0.1:5000/admin`.
2. Log in with admin credentials.
3. Add new job postings from the admin dashboard.
4. View all current job postings.

## Admin Credentials

- Username: `admin`
- Password: `admin123`

## Project Structure

- `app.py` — Flask application entrypoint
- `templates/` — HTML templates for the web pages
- `static/` — CSS and static assets
- `placement.db` — SQLite database file (generated automatically)
