## Requirements

- C++ compiler with C++17 support
- Terminal or command prompt
- Included course CSV dataset

No additional libraries or databases are required.

## Compilation

Open a terminal in the project directory.

### macOS/Linux

```bash
g++ -std=c++17 AdvisingProgram.cpp -o AdvisingProgram
```

### Windows (with GCC installed)

```powershell
g++ -std=c++17 AdvisingProgram.cpp -o AdvisingProgram.exe
```

## Running the Application

### macOS/Linux

```bash
./AdvisingProgram
```

### Windows

```powershell
.\AdvisingProgram.exe
```

## Usage

1. Launch the application.
2. Select the menu option to load course data.
3. Enter `courses.csv` when prompted for the filename.
4. Use the menu options to retrieve course information
   and explore prerequisite relationships.
5. Exit the application when finished.

## Project Structure

- ProjectTwo.cpp: Application source code
- courses.csv: Sample course dataset
- README.md: Compilation and usage instructions

## Technical Concepts

This project demonstrates the use of hash tables, directed
graphs, graph traversal, dependency resolution, topological
sorting, and cycle detection to solve academic course
planning problems.