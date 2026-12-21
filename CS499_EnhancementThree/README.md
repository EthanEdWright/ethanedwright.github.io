## Requirements

- Python 3
- MongoDB Server
- Python packages listed in requirements.txt

Tested using Python 3.9.6 and MongoDB 7.0.43 on macOS.

MongoDB must be installed and running before launching
the application.

## Installation

### macOS/Linux

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Database Setup

Run the database setup script:

```bash
python database_setup.py
```

The script automatically creates and configures the
database collection, establishes indexes and validation
rules, and imports the included CSV dataset.

The script can be executed repeatedly without duplicating
existing animal outcome records.

## Running the Application

```bash
python app.py
```

Open the following address in a web browser:

http://127.0.0.1:8050/

## Database Configuration

The application supports the following environment variables:

| Variable | Default |
|---|---|
| MONGO_URI | mongodb://localhost:27017 |
| MONGO_DATABASE | aac |

These variables allow database connection settings to be
configured without modifying the application source code.

The default configuration is intended for local development.
Production deployments should enable MongoDB authentication,
appropriate access controls, and secure connections.

## Automated Testing

Database integration tests use a separate database to
avoid modifying the primary application database.

### macOS/Linux

```bash
MONGO_DATABASE=aac_enhancement_test python database_setup.py

MONGO_DATABASE=aac_enhancement_test python -m unittest test_database -v
```

### Windows (PowerShell)

```powershell
$env:MONGO_DATABASE = "aac_enhancement_test"

python database_setup.py

python -m unittest test_database -v

Remove-Item Env:MONGO_DATABASE
```

All eight database integration tests passed during
development.

## Query Performance Results

The Water Rescue query was evaluated before and after
implementing the compound index.

| Metric | Before | After |
|---|---:|---:|
| Documents returned | 25 | 25 |
| Documents examined | 10,000 | 200 |
| Index keys examined | 0 | 200 |
| Execution time | 11 ms | 5 ms |

The compound index resulted in a 98% reduction in
documents examined without changing the number of
matching records.

Execution times represent individual measurements
and may vary between environments.

## Project Structure

- app.py: Application entry point
- callbacks.py: Dashboard interaction logic
- layout.py: Dashboard user interface
- filters.py: Database query construction
- CRUD_Python_Module.py: Database operations and aggregation
- database_setup.py: Database initialization and configuration
- test_database.py: Database integration tests
- test_filters.py: Filter tests
- requirements.txt: Python dependencies
- original/: Original CS 340 artifact and dataset
- original-working/: Original artifact adapted for local execution