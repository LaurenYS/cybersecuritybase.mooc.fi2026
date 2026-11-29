WEAK-PASSWORDS ?= True

# usage example : make clean_db WEAK-PASSWORDS=False
clean_db: manage.py
	@echo "Cleaning the database..."
	rm -f db.sqlite3
	.venv/bin/python3 manage.py makemigrations
	.venv/bin/python3 manage.py migrate
	.venv/bin/python3 manage.py populate --weak-passwords $(WEAK-PASSWORDS)

PORT ?= 8000

# usage example : make run PORT=8001
run: manage.py
	@echo "Running the Django development server on port $(PORT)..."
	.venv/bin/python3 manage.py runserver $(PORT)

setup: requirements.txt
	@echo "Setting up the virtual environment..."
	rm -rf .venv
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt
	make clean_db

migrations: manage.py
	@echo "Making migrations..."
	.venv/bin/python3 manage.py makemigrations
	.venv/bin/python3 manage.py migrate
