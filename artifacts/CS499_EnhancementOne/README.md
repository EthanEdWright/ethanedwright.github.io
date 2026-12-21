## Requirements

- Python 3
- MongoDB Server
- Dependencies listed in requirements.txt

MongoDB must be installed and running locally before
launching the application.

The default database is `aac`, and the collection is `animals`.

## Installation

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## Database Setup

Initialize the database using the included CSV dataset:

```bash
python database_setup.py
```

If the database already contains records, the script
will preserve them and skip the import.

## Running the Application

```bash
python app.py
```

Open the following address in a web browser:

http://127.0.0.1:8050/

## Project Structure

- app.py: Application entry point
- layout.py: Dashboard interface
- callbacks.py: Application interaction logic
- filters.py: Database query construction
- CRUD_Python_Module.py: MongoDB database operations
- database_setup.py: Dataset initialization
- test_filters.py: Automated filter tests
- requirements.txt: Python dependencies
- aac_shelter_outcomes.csv: Animal shelter dataset