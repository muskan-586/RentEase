# RentEase — Smart PG & Home Rental Management Platform

A Django starter application for discovering PGs, hostels and rental homes.

## Included in this first version
- Search verified properties by keyword, type and maximum monthly rent
- Property detail pages
- User registration, login and logout
- Owner property submission and dashboard
- Booking / visit requests with accept or decline actions
- Django admin verification of property listings
- Responsive Bootstrap interface

## Run locally (Windows / VS Code)

1. Install Python 3.10+.
2. Extract this folder and open it in VS Code.
3. Open the VS Code terminal in the `RentEase` folder.
4. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

5. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

6. Create database tables:

   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```

7. Create an admin account:

   ```powershell
   python manage.py createsuperuser
   ```

8. Start the website:

   ```powershell
   python manage.py runserver
   ```

9. Open `http://127.0.0.1:8000/` in your browser.
10. Open `http://127.0.0.1:8000/admin/`, sign in as admin, and approve a property by editing its **is_verified** field. Only verified properties appear in public search.

## Important
This is a development starter, not production-ready. Before deployment, replace the development secret key, set `DEBUG = False`, configure allowed hosts, secure media uploads, add email verification and strengthen validation/permissions. SQLite is used initially to make local setup easy.
