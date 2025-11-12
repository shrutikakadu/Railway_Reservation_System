1. Create a virtualenv and install requirements:
python -m venv venv
venv\Scripts\activate # windows
pip install -r requirements.txt


2. Create DB:
mysql -u root -p < database/railway.sql


3. Copy .env.example to .env and fill credentials.


4. Run app:
python app.py


Open http://127.0.0.1:5000