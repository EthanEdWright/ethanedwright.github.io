// ProjectTwo.cpp
// Advising Assistance Program
// Author: Ethan Wright
// Date: October 26, 2025

#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <unordered_map>   // For hash table implementation
#include <algorithm>
#include <cctype>

using namespace std;

// Each Course object stores its number, name, and prerequisite course numbers
struct Course {
    string courseNumber;             // Unique course ID (e.g., "CSCI101")
    string courseName;               // Course title (e.g., "Intro to Programming")
    vector<string> prerequisites;    // List of course numbers that are prerequisites
};

// Removes leading and trailing whitespace from a string
static inline string trim(const string& s) {
    size_t start = 0;
    // Move start index past whitespace characters
    while (start < s.size() && isspace(static_cast<unsigned char>(s[start]))) start++;
    size_t end = s.size();
    // Move end index backward past whitespace
    while (end > start && isspace(static_cast<unsigned char>(s[end - 1]))) end--;
    // Return substring containing only trimmed portion
    return s.substr(start, end - start);
}

// Converts all characters in a string to uppercase (for case-insensitive lookups)
static inline string toUpper(const string& s) {
    string out = s;
    for (char& c : out)
        c = static_cast<char>(toupper(static_cast<unsigned char>(c)));
    return out;
}

// Parses a single line from the CSV file and fills in a Course object
bool parseCourseLine(const string& line, Course& outCourse) {
    if (line.empty()) return false;  // Ignore empty lines

    vector<string> tokens;   // To hold split values from the CSV line
    string token;
    stringstream ss(line);   // Stream to read values separated by commas

    // Extract each comma-separated value
    while (getline(ss, token, ',')) {
        tokens.push_back(trim(token));   // Trim each field before storing
    }

    // Ensure at least the course number and name are present
    if (tokens.size() < 2) return false;

    // The first two tokens represent the course number and name
    outCourse.courseNumber = tokens[0];
    outCourse.courseName = tokens[1];
    outCourse.prerequisites.clear(); // Reset prerequisites before adding

    // Remaining tokens (if any) represent prerequisite course numbers
    for (size_t i = 2; i < tokens.size(); ++i) {
        if (!tokens[i].empty()) {
            outCourse.prerequisites.push_back(tokens[i]);
        }
    }
    return true;
}

// Loads all course data from a given CSV file into a hash table
bool loadCoursesFromFile(const string& filename, unordered_map<string, Course>& courseTable) {
    ifstream infile(filename);

    // Validate file opening
    if (!infile.is_open()) {
        cerr << "Error: Could not open file '" << filename << "'.\n";
        return false;
    }

    courseTable.clear();   // Clear any previously loaded data
    string line;
    int lineNumber = 0;

    // Process each line in the input file
    while (getline(infile, line)) {
        ++lineNumber;
        string trimmed = trim(line);
        if (trimmed.empty()) continue;   // Skip blank lines

        Course c;
        // Parse the line into a Course object
        if (!parseCourseLine(trimmed, c)) {
            // If line format is invalid, warn the user and continue
            cerr << "Warning: Line " << lineNumber << " invalid format, skipped.\n";
            continue;
        }

        // Insert the course into the hash table
        // Key = uppercase course number for case-insensitive searching
        courseTable[toUpper(c.courseNumber)] = c;
    }

    infile.close();

    // Validate that all prerequisites reference existing courses
    for (const auto& pair : courseTable) {
        const Course& c = pair.second;
        for (const string& pr : c.prerequisites) {
            string prUpper = toUpper(pr);
            // If prerequisite not found in hash table, warn the user
            if (courseTable.find(prUpper) == courseTable.end()) {
                cerr << "Warning: Prerequisite '" << pr << "' for '" << c.courseNumber
                    << "' not found in file.\n";
            }
        }
    }

    return true;
}

// Custom comparator to sort Course objects alphabetically by their course number
bool courseNumberComparator(const Course& a, const Course& b) {
    return toUpper(a.courseNumber) < toUpper(b.courseNumber);
}

// Displays a list of all courses in alphabetical order by course number
void printAllCourses(const unordered_map<string, Course>& courseTable) {
    // Check if any data has been loaded
    if (courseTable.empty()) {
        cout << "No course data loaded. Please load data first.\n";
        return;
    }

    // Copy values from hash table to a vector to allow sorting
    vector<Course> sorted;
    for (const auto& pair : courseTable) {
        sorted.push_back(pair.second);
    }

    // Sort using the custom comparator
    sort(sorted.begin(), sorted.end(), courseNumberComparator);

    cout << "Here is a sample schedule:\n";
    // Print each course number and name
    for (const Course& c : sorted) {
        cout << c.courseNumber << ", " << c.courseName << "\n";
    }
}

// Displays detailed information about a single course, including its prerequisites
void printCourseInfo(const unordered_map<string, Course>& courseTable, const string& courseNumberInput) {
    // Ensure that course data exists
    if (courseTable.empty()) {
        cout << "No course data loaded.\n";
        return;
    }

    // Normalize the input for consistent matching
    string query = toUpper(trim(courseNumberInput));

    // Attempt to locate the course in the hash table
    auto it = courseTable.find(query);

    // If the course is not found, display a helpful message
    if (it == courseTable.end()) {
        cout << "Course " << query << " not found.\n";
        return;
    }

    // Retrieve the course details
    const Course& c = it->second;
    cout << c.courseNumber << ", " << c.courseName << "\n";

    // Display prerequisites (if any)
    if (c.prerequisites.empty()) {
        cout << "Prerequisites: None\n";
    }
    else {
        cout << "Prerequisites: ";
        // Loop through all prerequisite course numbers
        for (size_t i = 0; i < c.prerequisites.size(); ++i) {
            string prUpper = toUpper(c.prerequisites[i]);
            auto prIt = courseTable.find(prUpper);
            if (prIt != courseTable.end()) {
                // Print prerequisite number and its name if found
                cout << c.prerequisites[i] << " (" << prIt->second.courseName << ")";
            }
            else {
                // Display warning if prerequisite course is missing from the data
                cout << c.prerequisites[i] << " (Not found)";
            }
            // Add a comma if there are more prerequisites to follow
            if (i + 1 < c.prerequisites.size()) cout << ", ";
        }
        cout << "\n";
    }
}

// Displays the main menu options to the user
void printMenu() {
    cout << "\n1. Load Data Structure\n";
    cout << "2. Print Course List\n";
    cout << "3. Print Course\n";
    cout << "9. Exit\n";
    cout << "What would you like to do? ";
}

int main() {
    cout << "Welcome to the course planner.\n";

    // Hash table for storing course data, where key = course number
    unordered_map<string, Course> courseTable;

    bool dataLoaded = false;  // Tracks if the user has successfully loaded data

    // Main program loop to process user input repeatedly
    while (true) {
        printMenu();  // Display the main menu each iteration

        string choiceLine;
        if (!getline(cin, choiceLine)) break;    // Exit gracefully if input stream closes
        string choiceTrim = trim(choiceLine);

        int choice = -1;
        try {
            // Convert string input to integer choice
            choice = stoi(choiceTrim);
        }
        catch (...) {
            // Invalid input results in a sentinel value
            choice = -999;
        }

        // Handle menu options
        if (choice == 1) {
            // User chose to load course data from a file
            cout << "Enter file name: ";
            string filename;
            if (!getline(cin, filename)) continue;
            filename = trim(filename);

            // Ensure the user provided a file name
            if (filename.empty()) {
                cout << "No file name entered.\n";
                continue;
            }

            // Attempt to load data and update flag
            bool ok = loadCoursesFromFile(filename, courseTable);
            if (ok) {
                dataLoaded = !courseTable.empty();
                cout << "Courses loaded successfully. (" << courseTable.size() << " courses)\n";
            }
            else {
                cout << "Failed to load courses.\n";
            }
        }
        else if (choice == 2) {
            // Print all courses in sorted order
            if (!dataLoaded) cout << "Load data first.\n";
            else printAllCourses(courseTable);
        }
        else if (choice == 3) {
            // Display a specific course and its prerequisites
            if (!dataLoaded) cout << "Load data first.\n";
            else {
                cout << "What course do you want to know about? ";
                string query;
                if (!getline(cin, query)) continue;
                printCourseInfo(courseTable, query);
            }
        }
        else if (choice == 9) {
            // Exit the program cleanly
            cout << "Thank you for using the course planner!\n";
            break;
        }
        else {
            // Handle any invalid or unexpected input
            cout << "Invalid option.\n";
        }
    }

    return 0;
}
