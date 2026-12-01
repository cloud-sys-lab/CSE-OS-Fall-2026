# CSE 5305 Project: Design and Performance Evaluation of a Multi-Threaded Thread Pool and Job Scheduler Using Semaphores and Condition Variables
Central question: "How does semaphore-based worker synchronization compare with condition-variable-based synchronization in a thread-pool job scheduler?"

## Deliverables
- Design Documentation: https://uconn-my.sharepoint.com/:w:/g/personal/sophia_gomez_reynoso_uconn_edu/IQBSG-L3rvbJRLHVmWJreNlIAeEinot1HHJjOxRYJZarHb8?e=hzZhhl
- Presentation: https://uconn-my.sharepoint.com/:p:/g/personal/sophia_gomez_reynoso_uconn_edu/IQAv_xZcXvNPR63i_vd8P_96AZZmrHjwqNOg7ahT4uFohEo?e=tG8NqC

Individual Project by Sophia Gomez Reynoso
----------------------------------------------------------
### Project Overview
This project compares two synchronization mechanisms used in multithreaded operating systems programming:
- Semaphore-Based Scheduler
- Condition Variable-Based Scheduler

Both implementations use:
- A shared FIFO job queue
- Two worker threads
- Identical workloads
- Performance statistics collection

The goal is to compare how semaphores and condition variables coordinate worker threads while processing the same set of jobs.

----------------------------------------------------------
### Selecting a Workload
Before running either implementation, select the workload type in the appropriate main.c file. Locate the following line:
'''int count = create_workload(jobs, WORKLOAD_MIXED);'''

Replace WORKLOAD_MIXED with one of the following options:
''' WORKLOAD_SMALL, WORKLOAD_BALANCED, WORKLOAD_HEAVY, WORKLOAD_MIXED'''


### Running Condition Variable Version
Navigate to the Condition Variable implementation directory:
''' cd cv-version '''

Compile:
''' gcc *.c ../shared/jobs.c ../shared/statistics.c ../shared/workloads.c -lpthread -o scheduler '''

Run:
''' ./scheduler '''


### Running Semaphore Version
Navigate to the Semaphore implementation directory:
''' cd sem-version '''

Compile:
''' gcc *.c ../shared/jobs.c ../shared/statistics.c ../shared/workloads.c -lpthread -o scheduler '''

Run:
''' ./scheduler '''


### Output
Program output includes:
- Worker thread activity
- Job start/completion messages
- Number of jobs processed
- Aggregate execution statistics
- Wall-clock runtime

Example:
''' Plain Text
Worker 1 started Job 1
Worker 2 started Job 2
Worker 1 completed Job 1
Worker 2 completed Job 2
 
===== Statistics =====
Total Jobs Processed: 10
Average Execution Time: ...
Wall Clock Runtime: ...
====================== '''