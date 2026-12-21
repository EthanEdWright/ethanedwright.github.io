---
layout: default
title: Algorithms and Data Structures
---
{% include navigation.html %}

[← Return to Portfolio](index.html)

# Algorithms and Data Structures

## Advising Assistance Program

### Project Overview

Originally developed in CS 300, the Advising Assistance
Program is a C++ application designed to assist academic
advisors in retrieving course information and identifying
course prerequisites.

### Technologies and Concepts

- C++
- Hash Tables
- Directed Graphs
- Graph Traversal
- Topological Sorting
- Cycle Detection

### Enhancements

The enhanced application expands upon the original course
lookup system by introducing graph-based prerequisite
management and course planning functionality.

The enhancements demonstrate:

- Representation of course prerequisite relationships
  using directed graphs.
- Efficient retrieval of course information.
- Identification of course dependencies.
- Topological ordering of prerequisite courses.
- Detection of circular prerequisite relationships.
- Improved handling of course data.

### Application Demonstration

![Image description](assets/images/course_plan.png)
![Image description](assets/images/good_dependency_check.png)
![Image description](assets/images/circular.png)
![Image description](assets/images/missing.png)

### Source Code

- [Original CS 300 Artifact](https://github.com/EthanEdWright/ethanedwright.github.io/blob/main/artifacts/CS499_EnhancementTwo/CS300_OriginalArtifact.cpp)
- [Enhanced Artifact](https://github.com/EthanEdWright/ethanedwright.github.io/tree/main/artifacts/CS499_EnhancementTwo)

---

## Enhancement Narrative

For the algorithms and data structures enhancement, I chose an Advising Assistance Program that I created in October of 2025 for my CS 300: Data Structures and Algorithms course. The program was developed in C++ and used to help academic advisers and students access course information. The original program reads in the course data from a CSV file, stores the data in a hash table, prints out all course names in alphanumeric order, and adds the ability to print out courses and their prerequisites by name. The original program was effective in meeting its goals, however, it did not have the capacity to examine the prerequisite relationships and to provide instruction in academic planning.

I chose this artifact for my ePortfolio because it allowed me to show my knowledge of algorithms and data structures, and was a good starting point for some improvements. I was not looking to create something new or for a new audience; I wanted to extend the existing functionality: I wanted to enhance the program from a simple course catalog to something more like an academic planning tool.

An important improvement was the incorporation of a directed graph with the adjacency list representation of prerequisite courses. This enabled me to write a valid course ordering algorithm that follows the prerequisites, that is, Kahn's topological sorting algorithm. The algorithm maintains a Hash Table for keeping track of incoming edges; a queue for courses that have no unmet prerequisites; and a vector for storing the sequence of courses that have been completed which yields an verage case time complexity of O(V + E), with V denoting the number of courses and E denoting the number of relationships between two courses where one is a prerequisite for the other.

I also added circular dependency detection and added improvements in prerequisite validation so that the program won't create an invalid order of courses. Furthermore, I created a customized course planning system where students can add previously taken courses and find out what courses are still available for them to take. This feature utilizes a hash set to give efficient membership lookups and to ensure duplication is not allowed.
Other enhancements included removing unnecessary algorithm runs, streamlining memory allocation and usage when sorting courses, tightening up input validation and organizing and documenting the code. These improvements show my skills in choosing and applying suitable data structures and algorithms to address real world computing challenges, taking into account efficiency, reliability and maintainability.

I met course outcome three, effective use of algorithmic principles and tradeoffs, with my implementation of a graph, topological sorting, circular dependency detection, and by considering time and space complexity of various ways to do things and chosing data structures that were appropriate for each task. For instance, the representation of the prerequisite relationships was optimized by using an adjacency list, and membership in the vector was optimized by using a hash set, which would allow for checking membership more quickly than repeatedly searching the vector.

The Course Outcome Four is based on well-founded techniques, skills, and tools for creating a computer solution that adds value, which I demonstrate with an application that integrated existing algorithms and data structures to produce a more useful academic advising system. The improved program benefits users by going beyond simple dissemination of course information, and actively helping users with academic planning.
The additional input validation and error handling shows some of the strides that were made towards Course Outcome Five, which is minimizing the impact of invalid data and unexpected user inputs on program functionality.

Going through the process of improving this artifact further helped me to gain more insight into how various algorithms and data structures can be used together to solve a problem. One of the best things I learned was that there is not necessarily a one size fits all approach to data structure in programs. The hash table worked well to get individual course information, but a directed graph was more suitable for analyzing the relationships between courses. Likewise, a queue proved helpful when dealing with courses that needed to be taken in order and a hash set helped to keep track of courses that were taken.

One of the main difficulties I had was getting used to algorithms that are based on graphs and how Kahn's algorithm sets a valid topological order. The key to successfully implementing the algorithm was to understand the relationship of incoming edges to remaining prerequisites, and the relationship between one course and its dependent courses. I was able to see how the algorithm worked by breaking the enhancement into smaller stages and testing each of the features individually, which helped me to understand how it interacts with the existing program.

I also gained a greater appreciation for evaluating the efficiency of existing code in removing unnecessary topological sorting operations and not copy course objects when creating an alphanumeric course list during the review process. The changes reinforced the notion that creating a computing solution is not just about getting the desired functionality; it is also about making sure it is efficient and operates well as the number of resources it needs to scale increases.

[Download Narrative (Word)](https://github.com/EthanEdWright/ethanedwright.github.io/blob/main/narratives/enhancement_two.docx)

---

[← Return to Portfolio](index.html)
