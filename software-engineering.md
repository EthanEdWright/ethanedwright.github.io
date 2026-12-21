---
layout: default
title: Software Engineering and Design
---
{% include navigation.html %}

[← Return to Portfolio](index.html)

# Software Engineering and Design

## Grazioso Salvare Animal Shelter Dashboard

### Project Overview

Originally developed in CS 340, this application provides
an interactive dashboard that assists an animal rescue
organization in identifying potential rescue dogs based
on specific search requirements.

### Technologies

- Python
- Dash
- MongoDB
- PyMongo
- Pandas
- Plotly
- Dash Leaflet

### Enhancements

The original application was refactored to improve its
architecture, maintainability, usability, and reliability.

The enhancements include:

- Separation of application logic into reusable modules.
- Improved database error handling.
- Additional animal type and age filtering options.
- Interactive map improvements.
- Animal summary statistics.
- Automated testing of filtering functionality.
- Improved code documentation and organization.

### Application Demonstration

![Image description](assets/images/dashboard.png)
![Image description](assets/images/animal_filter.png)
![Image description](assets/images/age_filter.png)
![Image description](assets/images/chart_map.png)

### Source Code

- [Original CS 340 Artifact](https://github.com/EthanEdWright/ethanedwright.github.io/tree/main/artifacts/CS499_EnhancementOne/original)
- [Enhanced Artifact](https://github.com/EthanEdWright/ethanedwright.github.io/tree/main/artifacts/CS499_EnhancementOne)

---

## Enhancement Narrative

The artifact that I chose to use for my software engineering and design enhancement is the Grazioso Salvare Animal Shelter Dashboard that I created in CS 340 Client/Server Development at Southern New Hampshire University. This is an application that was designed to view and analyze animal shelters data stored in a MongoDB database. It features an interactive interface with Python, Dash framework, Plotly, and Dash Leaflet that allows users to filter animal records, see breed distribution, and see animal locations on a map.

The initial application was built mostly in a Jupyter Notebook with the primary objective of fulfilling the functional needs of the course project. It showed a knowledge of connecting to a database and created some basic data visualization features, but it could be improved in terms of organization and functionality. This artifact was chosen to be used in my CS 499 Capstone project in order to illustrate how to redesign and improve an existing application with better software design.

This artifact is a choice that I made because it illustrates several key aspects of software development namely, application architecture, database integration, user interface design, and testing. It also was the chance to make improvement to a project rather than create an entirely new product, and that's something that software developers do from time to time.

The biggest change was splitting the application up from a single notebook to multiple Python modules. The application is now initialized in `app.py`, in the user interface is placed in `layout.py`, in interaction with the application are placed in `callbacks.py`, in the construction of the query to the MongoDB database are placed in the file `filters.py`, and in the operations on the database are placed in the file `CRUD_Python_Module.py`. It helps to make application easier to understand, maintain and expand due to separation of responsibilities, which means that changes made in one part of the application will not affect the unrelated parts of functionality.

I also added additional filtering options to the dashboard. The water, mountain and disaster rescue categories were updated with the addition of two new categories: animal type and age range. These selections can be combined in the filtering logic and the logic is compatible with the incompatible conditions. I also included summary statistics that will show the number of animals that matched, the average animal's age, and the most common animal type.

The visualization features were enhanced as well. The new breed distribution chart is simplified for easier interpretation and the 10 most common breeds are listed; the rest of the breeds are grouped under an Other category. Marker clustering, a marker highlighting the selected animal and a marker details panel that slides up when a marker is clicked were added. When handling larger datasets, these changes make the dashboard more useful.
Lastly, I enhanced the reliability and maintainability of the application by implementing database error handling, validating the coordinates, documenting the code and using automated unit testing. There are now 15 unit tests for the filtering module, including rescue categories, animal types, age ranges, combined filters, and query independence. This combination of enhancements shows that I can enhance the functionality and inner workings of a software application.

This improvement mainly targets the fourth CS program outcome, the application of computing techniques, skills and tools to design and create solutions that achieve value and achieve industry specific objectives. I made the dashboard more maintainable and reliable by restructuring it, enhancing filtering and visualization, as well as incorporating error handling and testing to the software. The improved dashboard also offers more value for users to access animal shelter data more efficiently.

The enhancement will also contribute to the second program outcome which is focused on professional quality communication in various audiences. The dashboard displays database data in interactive tables, charts, maps and summary statistics, making it easier for users to comprehend the information. Furthermore, with the improved code organization, comments and documentation, the application is easier for others to review and maintain.
I also had some progress in being able to design and test the filtering logic in order to accomplish the third program outcome. When building MongoDB queries from multiple selection, it was important to consider the combination of conditions, as well as cases where combinations of filters do not result in similar outputs. This enhancement is a bit of algorithmic problem-solving but I'll be working on this outcome more directly with my algorithms and data structures enhancement.

Overall, my outcome coverage plan continues to emphasize the three capstone enhancements as means to show various aspects of computer science. This artefact will be my main example of software engineering and design and my further developments will be used to give further evidence to my knowledge of algorithms, data structures and database development.

Improving this artefact gave me a better insight into software organization and maintainability. As I was initially creating the dashboard, my foremost concern was to get the application running and meeting the requirements of the assignment. When I revisited the project, I realized that code that was functional is not well designed. An application can be working as intended, but still be hard to understand, troubleshoot or change.
A big learning in this process was to divide an application into various modules with well-defined responsibilities. It was a challenge to separate the layout, the callbacks, the filtering and the database logic into separate files, so I needed to think carefully about how the various elements interacted. Learned more about user interaction and how it triggers database queries and how the results of those queries are used on the dashboard.
I faced some problems as well in enhancing the interactive map. A couple of times, the application returned 'callback errors' since some elements of the map were not present at the moment of registering the callback. This necessitated a redesign of the map components to allow them to be dynamically updated with the data, but still be part of the layout. The second issue was dealing with invalid or missing geographic coordinates, and keeping the chosen animal's information up-to-date with the changes in the filters. I realized the importance of dealing with application state and with the fact that I might find unexpected data conditions as I worked through these problems.

An invaluable learning experience was the handling of errors. I found that returning no animals when the database query returned no results could mask the connection issues and allow them to be mistaken for no animals matching the filter. By making this behaviour better, I learned the need for error handling at the correct level of an application, and the need to clearly communicate errors to users.

I also had a change in approach to the project when I decided to add the unit tests. Rather than relying entirely on manually interacting with the dashboard, I could verify that individual filtering functions produced the expected MongoDB queries. I got an understanding of the type of issues that can be detected through automated tests and how they help preserve functionality when making changes to existing code by running different age boundaries, incompatible filter combinations, and multiple queries.


[Download Narrative (Word)](https://github.com/EthanEdWright/ethanedwright.github.io/blob/main/narratives/enhancement_one.docx)

---

[← Return to Portfolio](index.html)
