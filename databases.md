---
layout: default
title: Databases
---
{% include navigation.html %}

[← Return to Portfolio](index.html)

# Databases

## Grazioso Salvare Animal Shelter Dashboard

### Project Overview

This enhancement builds upon the CS 340 animal shelter
dashboard previously improved under the software engineering
and design category.

The database enhancement focuses on query optimization,
database-side processing, data integrity, and reproducibility.

### Technologies and Concepts

- Python
- MongoDB
- PyMongo
- Compound Indexing
- Aggregation Pipelines
- Schema Validation
- Database Integration Testing

### Enhancements

- Compound indexing for rescue category queries.
- Database-side statistical processing using aggregation
  pipelines.
- Schema validation to enforce data integrity.
- Unique compound indexing to prevent duplicate shelter
  outcome records.
- Automated database initialization and dataset importing.
- Environment-based database connection configuration.
- Automated database integration testing.

### Query Performance Results

The Water Rescue query was evaluated before and after
implementing a compound index.

| Metric | Before | After |
|---|---:|---:|
| Documents returned | 25 | 25 |
| Documents examined | 10,000 | 200 |
| Execution time | 11 ms | 5 ms |
| Execution strategy | Collection Scan | Index Scan + Fetch |

The compound index resulted in a **98% reduction in
documents examined** without changing the query results.

Execution times represent individual measurements and may
vary between environments.

### Testing Results

All eight automated database integration tests passed.

The database setup script was also successfully tested
against a fresh MongoDB database, importing all 10,000
records and preventing duplicate imports.

### Application Demonstration

![Image description](assets/images/performance.png)
![Image description](assets/images/tests.png)

### Source Code

- [Original CS 340 Artifact](https://github.com/EthanEdWright/ethanedwright.github.io/tree/main/artifacts/CS499_EnhancementThree/original)
- [Software Engineering Enhancement](https://github.com/EthanEdWright/ethanedwright.github.io/tree/main/artifacts/CS499_EnhancementOne)
- [Database Enhancement](https://github.com/EthanEdWright/ethanedwright.github.io/tree/main/artifacts/CS499_EnhancementThree)

---

## Enhancement Narrative

This artifact is the Grazioso Salvare Animal Shelter Dashboard, which was designed for use in my Client/Server Development (CS 340) class as project two. This application utilizes Python, Dash and MongoDB to create an interactive dashboard for an animal rescue group that wants to determine which dogs may be good candidates for rescue. Users can filter animal shelter records based on specific rescue requirements, interact with a data table, geographical map and a breed distribution chart. This artifact was previously improved by me in my capstone in software engineering and design. In this enhancement, I focused my attention on database performance, data integrity and database management.

This artifact was chosen for the ePortfolio because it provides an example of a relationship between a database and the application being developed. While the original application was able to retrieve and display information from the database successfully, there were several opportunities for improvement in the way information was stored, retrieved, validated and processed in the database.

A key change was the addition of compound indexing to improve queries that are commonly run on the database. When I used MongoDB's explain() feature I found out that the original Water Rescue query was running a criteria on all 10,000 documents and was returning 25 that matched. With the animal type, sex, and age fields in a compound index, MongoDB was able to retrieve the same results from just 200 documents instead of 4000, making it 98% faster. This enhancement illustrated the need to build indexes for the specific patterns of queries that are executed in an application.

Additionally, I used MongoDB pipelines to compute summary statistics and breed distributions directly in the database instead of solely using Pandas. Also I added a unique compound index as well as schema validation to further ensure data integrity and to avoid having duplicate animal outcome records.

I wrote a script to setup the database so that it's easy to maintain and is portable, it creates the database with all the necessary indexes and validation rules, imports the original data without adding any duplicates. Additionally, I wrote 8 automated database integration tests which all passed. All of these improvements illustrate my skills in database optimization, data processing, schema design, application integration, and software testing.

For Outcome Three, I explored various different strategies for executing the query on the database, and analyzed the pros and cons of the indexes. I used actual execution statistics to assess the effectiveness of an index, rather than taking it for granted that an index would help an application run faster.

To fulfill the requirements of Outcome Four, MongoDB aggregation pipelines, schema validation, compound indexes, and automated database initialization were implemented. These methods enhanced the reliability and maintainability of the application, and it supported the purpose of the application.

I also made some progress towards Outcome Five by adding database-level validation, and removing duplicate records and placing database connection properties into environment variables that can be configured. I didn't use server-side authentication, but these modifications provide a basis for better database security configuration and management.

Moreover, I worked on the development of technical documentation explaining how to install, configure, run and test the application to work, which was a contribution to Outcome Two. It is one more area of outcome coverage that emerged as I worked towards making the artifact reproducible.
During this enhancement I have learned more about the role of the database than just storing and retrieving data. I learned the concepts of indexing that can drastically reduce the amount of work a database has to do to return the results of a query, as well as concepts of aggregation pipelines that can use the database to do calculations that would otherwise be done in the application.

A problem that I had was to preserve the integrity of the data while not destroying the existing information. I noticed in the data set that there were animals with more than one identifier. At first it was thought that it was a sensible idea to impose uniqueness on the animal identifier. But when more was discovered, it was found that each animal could have several different valid shelters. This drove me to adopt a new compound key that is made up of the animal identifier and the outcome time. I also found a record with a negative age and I worked around it by just marking the age as unknown instead of deleting the record or setting an incorrect age.

One of the difficulties was how to include MongoDB aggregation into the dashboard while preserving the same filtering functionality provided in the tables. I solved this by using MongoDB for main dashboard statistics, and PANDAS calculations when users used the native filters on the dashboard tables. This assisted me in understanding that there are trade-offs in the design of the application and that they must be taken into account when selecting an appropriate solution.

Lastly, I understood the need to produce software that can be replicated in various settings. Automated database initialization, dependency documentation and integration testing allowed me to recreate the database, and test the application to ensure it continued to work as intended.
In general, this improvement had a beneficial effect on my understanding of database design, optimization and reliability. It emphasised the importance of testing technical decisions and taking into account the interaction of other developers with the software application and other users.


[Download Narrative (Word)](https://github.com/EthanEdWright/ethanedwright.github.io/blob/main/narratives/enhancement_three.docx)

---

[← Return to Portfolio](index.html)
