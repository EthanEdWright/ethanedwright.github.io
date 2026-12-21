// AdvisingProgram.cpp
// Enhanced Advising Assistance Program
// Author: Ethan Wright
// Originally created: October 26, 2025
// Enhanced: November 29, 2026
// CS 499 - Algorithms and Data Structures Enhancement

#include <algorithm>
#include <cctype>
#include <fstream>
#include <iostream>
#include <queue>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using namespace std;

// -----------------------------------------------------------------------------
// Course records and data representation
// -----------------------------------------------------------------------------
struct Course {
    string courseNumber;             // Unique course ID (e.g., "CSCI101")
    string courseName;               // Course title (e.g., "Intro to Programming")
    vector<string> prerequisites;    // List of course numbers that are prerequisites
};

// -----------------------------------------------------------------------------
// String utilities
// -----------------------------------------------------------------------------

// Remove surrounding whitespace from CSV fields and user input.
static inline string trim(const string& s) {
    size_t start = 0;
    while (start < s.size() && isspace(static_cast<unsigned char>(s[start]))) {
        start++;
    }
    size_t end = s.size();
    while (end > start && isspace(static_cast<unsigned char>(s[end - 1]))) {
        end--;
    }
    return s.substr(start, end - start);
}

// Converts all characters in a string to uppercase (for case-insensitive lookups)
static inline string toUpper(const string& s) {
    string out = s;
    for (char& c : out) {
        c = static_cast<char>(toupper(static_cast<unsigned char>(c)));
    }
    return out;
}

// -----------------------------------------------------------------------------
// CSV parsing and loading
// -----------------------------------------------------------------------------

// Expected format: course number, course name, optional prerequisite IDs.
// This simple parser assumes fields do not contain embedded commas.
bool parseCourseLine(const string& line, Course& outCourse) {
    if (line.empty()) {  // Ignore empty lines
        return false;
    }

    vector<string> tokens;
    string token;
    stringstream ss(line);

    while (getline(ss, token, ',')) {
        tokens.push_back(trim(token));
    }

    // Ensure the course number and name both exist
    if (tokens.size() < 2 ||
        tokens[0].empty() ||
        tokens[1].empty()) {
        return false;
    }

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
        if (trimmed.empty()) {   // Skip blank lines
            continue;
        }

        Course c;
        if (!parseCourseLine(trimmed, c)) {
            cerr << "Warning: Line " << lineNumber << " invalid format, skipped.\n";
            continue;
        }

        // Normalize keys so lookups and duplicate checks are case-insensitive.
        string courseKey = toUpper(c.courseNumber);

        // Prevent duplicate course numbers from overwriting existing data
        if (courseTable.count(courseKey) > 0) {
            cerr << "Warning: Duplicate course number '"
                 << c.courseNumber
                 << "' on line " << lineNumber
                 << ", skipped.\n";

            continue;
        }

        courseTable[courseKey] = c;
    }

    infile.close();

    // Check references after loading every row; prerequisites may appear later in the file.
    // Warn here but allow the catalog to load for inspection.
    for (const auto& pair : courseTable) {
        const Course& c = pair.second;
        for (const string& pr : c.prerequisites) {
            string prUpper = toUpper(pr);
            if (courseTable.find(prUpper) == courseTable.end()) {
                cerr << "Warning: Prerequisite '" << pr << "' for '" << c.courseNumber
                    << "' not found in file.\n";
            }
        }
    }

    return true;
}

// -----------------------------------------------------------------------------
// Graph construction and dependency algorithms
// -----------------------------------------------------------------------------

// Build an adjacency list: each prerequisite points to its dependent courses.
// Average time and space: O(V + E), where V = courses and E = prerequisite links.
unordered_map<string, vector<string>> buildPrerequisiteGraph(
    const unordered_map<string, Course>& courseTable) {

    unordered_map<string, vector<string>> graph;

    // Include isolated courses and courses with no outgoing edges.
    for (const auto& pair : courseTable) {
        graph[pair.first] = vector<string>();
    }

    // Create directed edges from prerequisites to dependent courses
    for (const auto& pair : courseTable) {
        const Course& course = pair.second;

        for (const string& prerequisite : course.prerequisites) {
            string prerequisiteUpper = toUpper(prerequisite);

            // Missing references are checked separately by validatePrerequisites().
            if (courseTable.find(prerequisiteUpper) != courseTable.end()) {
                graph[prerequisiteUpper].push_back(pair.first);
            }
        }
    }

    return graph;
}

// Kahn's algorithm returns a topological order, or a partial order if a cycle exists.
// Average time: O(V + E); auxiliary space: O(V). The graph remains unchanged.
vector<string> topologicalSort(
    const unordered_map<string, vector<string>>& graph) {

    unordered_map<string, int> inDegree; // Remaining incoming edges per course
    queue<string> readyCourses;        // FIFO queue of courses with no remaining prerequisites
    vector<string> completionOrder;

    // Initialize all vertices, then count incoming edges.
    for (const auto& pair : graph) {
        inDegree[pair.first] = 0;
    }

    for (const auto& pair : graph) {
        for (const string& dependent : pair.second) {
            inDegree[dependent]++;
        }
    }

    // Add courses with no prerequisites to the queue
    for (const auto& pair : inDegree) {
        if (pair.second == 0) {
            readyCourses.push(pair.first);
        }
    }

    // Process courses in prerequisite order
    while (!readyCourses.empty()) {
        string current = readyCourses.front();
        readyCourses.pop();

        completionOrder.push_back(current);

        // Simulate completing this course by removing its outgoing edges.
        for (const string& dependent : graph.at(current)) {
            inDegree[dependent]--;

            // Add the course to the queue when all dependencies are satisfied
            if (inDegree[dependent] == 0) {
                readyCourses.push(dependent);
            }
        }
    }

    return completionOrder;
}

// Reject missing references and cycles before generating a plan.
// The optional output pointer lets callers reuse the validated order without sorting twice.
bool validatePrerequisites(
    const unordered_map<string, vector<string>>& graph,
    const unordered_map<string, Course>& courseTable,
    vector<string>* validatedOrder = nullptr) {

    bool isValid = true;

    // Check the original records because missing references were excluded from the graph.
    for (const auto& pair : courseTable) {
        const Course& course = pair.second;

        for (const string& prerequisite : course.prerequisites) {
            if (courseTable.find(toUpper(prerequisite)) == courseTable.end()) {
                cout << "Error: " << course.courseNumber
                     << " requires missing course "
                     << prerequisite << ".\n";

                isValid = false;
            }
        }
    }

    // A cycle prevents at least one vertex from ever reaching in-degree zero.
    vector<string> order = topologicalSort(graph);

    if (order.size() != graph.size()) {
        cout << "Error: Circular prerequisite dependency detected.\n";
        isValid = false;
    }

    // Only write to the caller's vector when validation succeeds.
    if (isValid && validatedOrder != nullptr) {
        *validatedOrder = order;
    }

    return isValid;
}

// -----------------------------------------------------------------------------
// Personalized course planning
// -----------------------------------------------------------------------------

// Collect unique, normalized course IDs; a hash set provides average O(1) membership checks.
unordered_set<string> getCompletedCourses(
    const unordered_map<string, Course>& courseTable) {

    unordered_set<string> completedCourses;
    string input;

    cout << "\nEnter completed course numbers one at a time.\n";
    cout << "Enter DONE when finished.\n";

    while (true) {
        cout << "Course number: ";

        if (!getline(cin, input)) {
            break;
        }

        input = toUpper(trim(input));

        if (input == "DONE") {
            break;
        }

        if (courseTable.find(input) == courseTable.end()) {
            cout << "Invalid course number.\n";
            continue;
        }

        // Prevent duplicate completed courses
        if (completedCourses.count(input) > 0) {
            cout << "Course already marked as completed.\n";
            continue;
        }

        completedCourses.insert(input);
        cout << input << " marked as completed.\n";
    }

    return completedCourses;
}

// Classify unfinished courses by their direct prerequisites.
// Average time: O(V log V + E), including validation and sorting; auxiliary space: O(V).
// Completion history is self-reported and applies only to this request.
void printPersonalizedCoursePlan(
    const unordered_map<string, Course>& courseTable,
    const unordered_map<string, vector<string>>& graph) {

    // Ensure prerequisite data is valid before planning
    if (!validatePrerequisites(graph, courseTable)) {
        cout << "Unable to generate a valid course plan.\n";
        return;
    }

    unordered_set<string> completedCourses =
        getCompletedCourses(courseTable);

    vector<string> availableCourses;
    vector<string> lockedCourses;

    for (const auto& pair : courseTable) {
        const string& courseNumber = pair.first;
        const Course& course = pair.second;

        // Skip courses the student has already completed
        if (completedCourses.count(courseNumber) > 0) {
            continue;
        }

        bool prerequisitesMet = true;

        // One missing prerequisite is enough to make a course unavailable.
        for (const string& prerequisite : course.prerequisites) {
            if (completedCourses.count(toUpper(prerequisite)) == 0) {
                prerequisitesMet = false;
                break;
            }
        }

        if (prerequisitesMet) {
            availableCourses.push_back(courseNumber);
        } else {
            lockedCourses.push_back(courseNumber);
        }
    }

    // Sort courses for consistent display
    sort(availableCourses.begin(), availableCourses.end());
    sort(lockedCourses.begin(), lockedCourses.end());

    // Display student progress
    cout << "\n--- Personalized Course Plan ---\n";
    cout << "Total courses: " << courseTable.size() << "\n";
    cout << "Completed courses: " << completedCourses.size() << "\n";
    cout << "Available courses: " << availableCourses.size() << "\n";
    cout << "Locked courses: " << lockedCourses.size() << "\n";

    // Display available courses
    cout << "\nAvailable Courses:\n";

    if (availableCourses.empty()) {
        cout << "None\n";
    }

    for (const string& courseNumber : availableCourses) {
        const Course& course = courseTable.at(courseNumber);

        cout << course.courseNumber << " - "
             << course.courseName << "\n";
    }

    // Display locked courses and missing prerequisites
    cout << "\nLocked Courses:\n";

    if (lockedCourses.empty()) {
        cout << "None\n";
    }

    for (const string& courseNumber : lockedCourses) {
        const Course& course = courseTable.at(courseNumber);

        cout << course.courseNumber << " - "
             << course.courseName << "\n";

        cout << "  Missing prerequisites: ";

        for (const string& prerequisite : course.prerequisites) {
            if (completedCourses.count(toUpper(prerequisite)) == 0) {
                cout << prerequisite << " ";
            }
        }

        cout << "\n";
    }

    if (completedCourses.size() == courseTable.size()) {
        cout << "\nCongratulations! All courses have been completed.\n";
    }
}

// -----------------------------------------------------------------------------
// Course catalog and result display
// -----------------------------------------------------------------------------

// Display the validated topological order using names from the original course table.
void printCompletionOrder(
    const unordered_map<string, vector<string>>& graph,
    const unordered_map<string, Course>& courseTable) {

    vector<string> order;

    // Validate prerequisites and retrieve the calculated order
    if (!validatePrerequisites(graph, courseTable, &order)) {
        cout << "Unable to generate a valid course order.\n";
        return;
    }

    cout << "\nRecommended Course Completion Order:\n";

    for (size_t i = 0; i < order.size(); ++i) {
        const Course& course = courseTable.at(order[i]);

        cout << i + 1 << ". "
             << course.courseNumber << " - "
             << course.courseName << "\n";
    }
}

// Displays all courses in alphabetical order by course number
void printAllCourses(
    const unordered_map<string, Course>& courseTable) {

    if (courseTable.empty()) {
        cout << "No course data loaded. Please load data first.\n";
        return;
    }

    // Store only the course numbers instead of entire Course objects
    vector<string> sortedCourseNumbers;

    for (const auto& pair : courseTable) {
        sortedCourseNumbers.push_back(pair.first);
    }

    sort(sortedCourseNumbers.begin(), sortedCourseNumbers.end());

    cout << "Here is a sample schedule:\n";

    // Retrieve course information from the hash table
    for (const string& courseNumber : sortedCourseNumbers) {
        const Course& course = courseTable.at(courseNumber);

        cout << course.courseNumber << ", "
             << course.courseName << "\n";
    }
}

// Displays detailed information about a single course, including its prerequisites
void printCourseInfo(const unordered_map<string, Course>& courseTable, const string& courseNumberInput) {
    if (courseTable.empty()) {
        cout << "No course data loaded.\n";
        return;
    }

    // Normalize the input for consistent matching
    string query = toUpper(trim(courseNumberInput));

    auto it = courseTable.find(query);

    if (it == courseTable.end()) {
        cout << "Course " << query << " not found.\n";
        return;
    }

    const Course& c = it->second;
    cout << c.courseNumber << ", " << c.courseName << "\n";

    if (c.prerequisites.empty()) {
        cout << "Prerequisites: None\n";
    } else {
        cout << "Prerequisites: ";
        for (size_t i = 0; i < c.prerequisites.size(); ++i) {
            string prUpper = toUpper(c.prerequisites[i]);
            auto prIt = courseTable.find(prUpper);
            if (prIt != courseTable.end()) {
                cout << c.prerequisites[i] << " (" << prIt->second.courseName << ")";
            } else {
                cout << c.prerequisites[i] << " (Not found)";
            }
            if (i + 1 < c.prerequisites.size()) {
                cout << ", ";
            }
        }
        cout << "\n";
    }
}

// -----------------------------------------------------------------------------
// Command-line interface
// -----------------------------------------------------------------------------

// Display the available menu commands.
void printMenu() {
    cout << "\n1. Load Data Structure\n";
    cout << "2. Print Course List\n";
    cout << "3. Print Course\n";
    cout << "4. Generate Course Completion Order\n";
    cout << "5. Validate Prerequisite Dependencies\n";
    cout << "6. Generate Personalized Course Plan\n";
    cout << "9. Exit\n";
    cout << "What would you like to do? ";
}

int main() {
    cout << "Welcome to the course planner.\n";

    // Keep the catalog and its graph synchronized when a new file loads.
    unordered_map<string, Course> courseTable;

    unordered_map<string, vector<string>> prerequisiteGraph;

    bool dataLoaded = false;

    // Main program loop to process user input repeatedly
    while (true) {
        printMenu();

        string choiceLine;
        if (!getline(cin, choiceLine)) {    // Exit gracefully if input stream closes
            break;
        }
        string choiceTrim = trim(choiceLine);

        int choice = -1;

        try {
            size_t processedCharacters;

            choice = stoi(choiceTrim, &processedCharacters);

            // Reject input containing unexpected characters
            if (processedCharacters != choiceTrim.size()) {
                choice = -999;
            }
        } catch (...) {
            choice = -999;
        }

        if (choice == 1) {
            cout << "Enter file name: ";
            string filename;
            if (!getline(cin, filename)) {
                continue;
            }
            filename = trim(filename);

            if (filename.empty()) {
                cout << "No file name entered.\n";
                continue;
            }

            // Rebuild the graph only after a successful file load.
            bool ok = loadCoursesFromFile(filename, courseTable);
            if (ok) {
                dataLoaded = !courseTable.empty();
                prerequisiteGraph = buildPrerequisiteGraph(courseTable);
                cout << "Courses loaded successfully. (" << courseTable.size() << " courses)\n";
            } else {
                cout << "Failed to load courses.\n";

                if (dataLoaded) {
                    cout << "Previously loaded course data has been retained.\n";
                }
            }
        } else if (choice == 2) {
            if (!dataLoaded) {
                cout << "Load data first.\n";
            } else {
                printAllCourses(courseTable);
            }
        } else if (choice == 3) {
            if (!dataLoaded) {
                cout << "Load data first.\n";
            } else {
                cout << "What course do you want to know about? ";
                string query;
                if (!getline(cin, query)) {
                    continue;
                }
                printCourseInfo(courseTable, query);
            }
        } else if (choice == 4) {
            if (!dataLoaded) {
                cout << "Load data first.\n";
            } else {
                printCompletionOrder(prerequisiteGraph, courseTable);
            }
        } else if (choice == 5) {
            if (!dataLoaded) {
                cout << "Load data first.\n";
            } else {
                if (validatePrerequisites(prerequisiteGraph, courseTable)) {
                    cout << "All prerequisite dependencies are valid.\n";
                } else {
                    cout << "Prerequisite validation failed.\n";
                }
            }
        } else if (choice == 6) {
            if (!dataLoaded) {
                cout << "Load data first.\n";
            } else {
                printPersonalizedCoursePlan(
                    courseTable, prerequisiteGraph);
            }
        } else if (choice == 9) {
            cout << "Thank you for using the course planner!\n";
            break;
        } else {
            cout << "Invalid option.\n";
        }
    }

    return 0;
}