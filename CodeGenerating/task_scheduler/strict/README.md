# Task Scheduler

## Project Overview

### Background

Task scheduling is a fundamental problem in operating systems, distributed computing, and workflow management. The goal is to assign computational tasks to available workers (processors, machines, threads) in a way that optimizes certain objectives such as minimizing total completion time (makespan), meeting deadlines, or maximizing resource utilization. This scheduler implements a flexible task scheduling system that handles various real-world constraints including priorities, deadlines, and resource management across multiple workers.

### Problem Definition

Given a set of tasks with their attributes (priority, duration, deadline) and a set of workers with their capacities, produce an optimal schedule that assigns each task to a worker with specific start and end times, while respecting all constraints and optimizing for minimal makespan.

## Functional Specification

### Task Definition

A task is defined by the following attributes:

- **task_id** (string): Unique identifier for the task
- **name** (string, optional): Human-readable name, defaults to task_id
- **priority** (integer): Scheduling priority where higher values indicate higher priority
- **duration** (integer): Time units required to complete the task
- **deadline** (integer, optional): Time by which the task should complete

Tasks with higher priority values are scheduled before tasks with lower priority when competing for the same time slot.

### Worker Definition

A worker is defined by:

- **worker_id** (string): Unique identifier for the worker
- **name** (string, optional): Human-readable name, defaults to worker_id
- **efficiency** (float, optional): Worker efficiency factor, defaults to 1.0. A worker with efficiency 0.5 takes twice as long to complete tasks.
- **available_from** (integer, optional): Time when worker becomes available, defaults to 0
- **available_until** (integer, optional): Time when worker becomes unavailable, defaults to unlimited

### Scheduling Behavior

When scheduling tasks:
1. Tasks are sorted by priority (descending), then by deadline (ascending, with no-deadline tasks last)
2. Each task is assigned to the worker that can start it earliest
3. Workers process tasks sequentially - a worker's next task starts when the previous ends
4. Actual task duration is calculated as: `duration / worker.efficiency`

### Multi-Worker Scheduling

When multiple workers are available:
- The scheduler assigns each task to the worker with the earliest available time slot
- This naturally distributes work across workers
- Workers operate in parallel - tasks on different workers can run simultaneously
- The makespan is the maximum end_time across all scheduled tasks

### Deadline Handling

- If a task's scheduled end_time exceeds its deadline, it is recorded as a deadline violation
- Deadline violations include the task_id and the tardiness (end_time - deadline)
- Tasks are still scheduled even if they will violate deadlines
- Total tardiness is the sum of all individual tardiness values

### Output Format

The scheduler returns a dictionary containing:
- **scheduled_tasks**: List of scheduled task objects with task_id, worker_id, start_time, end_time, actual_duration
- **makespan**: Total time to complete all tasks (maximum end_time)
- **total_tardiness**: Sum of all deadline violations
- **deadline_violations**: List of {task_id, tardiness} for tasks that missed deadlines
- **unscheduled_tasks**: List of task_ids that could not be scheduled
- **warnings**: List of warning messages
- **critical_path**: List of task_ids on the critical path (empty for independent tasks)

### Additional Task Attributes and Dependency Handling

Tasks may specify a dependencies field containing a list of task_id strings representing prerequisite tasks that must complete before the dependent task can start; when dependencies are present the scheduler constructs a directed acyclic graph (DAG) and performs topological sorting to determine valid execution order, detecting cycles and reporting them as errors with all tasks marked unscheduled; for acyclic graphs the scheduler computes earliest start times based on predecessor completion times and uses critical path analysis to identify the longest path through the dependency graph which determines the theoretical minimum makespan; the critical_path field in output contains task_ids on this path; deadline propagation ensures that if a task has a deadline its predecessors inherit effective deadlines computed as (successor_deadline - successor_duration) recursively; tasks may also specify resource_requirements as a list of objects with type (CPU/MEMORY/GPU/DISK/NETWORK), amount (float), and exclusive (boolean) fields where the scheduler tracks resource allocation per time unit per worker and ensures requirements don't exceed worker capacity defined in the capacity field as a dict mapping resource type names to float amounts; time_window constraints with earliest_start, latest_start, earliest_finish, latest_finish fields restrict when tasks can be scheduled with window propagation through dependency chains; the scheduling_policy parameter accepts PRIORITY_FIRST (default), EARLIEST_DEADLINE_FIRST, SHORTEST_JOB_FIRST, CRITICAL_PATH_FIRST (prioritizes tasks with zero slack), or FAIR_SHARE (balances load across workers); preemption_policy accepts NONE (default), PRIORITY_BASED (preempt if new task priority exceeds running task by 2+), DEADLINE_BASED (preempt if new task has earlier deadline), or RESOURCE_BASED (preempt if new task requires 1.5x more resources); preemptible tasks set preemptible=True and can be interrupted mid-execution with remaining work tracked and resumed later; worker tags and task tags enable affinity scheduling where tasks are assigned to workers with matching tags; data_locality field on tasks specifies required worker tag for data-local execution; the load balancer tracks task counts per worker and selects workers based on policy - FAIR_SHARE uses task count as primary sort key while other policies use earliest available slot; resource allocation is tracked per time unit allowing concurrent tasks on the same worker when combined resource usage fits within capacity; exclusive resources cannot be shared even if capacity would allow it.

## Constraints & Restrictions

- task_id and worker_id must be non-empty strings
- priority must be an integer (can be negative)
- duration must be a positive integer
- deadline, if specified, must be a positive integer
- efficiency must be a positive float (0 < efficiency)
- At least one worker must be provided
- Task list may be empty (returns empty schedule with warnings containing "No tasks to schedule")

## Function Signature

```python
def schedule_tasks(
    tasks: List[dict],
    workers: List[dict],
    scheduling_policy: str = "PRIORITY_FIRST",
    preemption_policy: str = "NONE"
) -> dict:
    """
    Schedule tasks across workers.
    
    Args:
        tasks: List of task definitions, each containing:
            - task_id (str): Required unique identifier
            - name (str): Optional display name
            - priority (int): Required scheduling priority
            - duration (int): Required time to complete
            - deadline (int): Optional completion deadline
            - dependencies (List[str]): Optional list of prerequisite task_ids
            - resource_requirements (List[dict]): Optional resource needs
            - time_window (dict): Optional scheduling window constraints
            - preemptible (bool): Optional, default False
            - tags (List[str]): Optional worker affinity tags
            - data_locality (str): Optional required worker tag
            
        workers: List of worker definitions, each containing:
            - worker_id (str): Required unique identifier
            - name (str): Optional display name
            - capacity (dict): Optional resource capacities {type: amount}
            - available_from (int): Optional start availability
            - available_until (int): Optional end availability
            - efficiency (float): Optional speed factor, default 1.0
            - tags (List[str]): Optional capability tags
            
        scheduling_policy: One of PRIORITY_FIRST, EARLIEST_DEADLINE_FIRST,
                          SHORTEST_JOB_FIRST, CRITICAL_PATH_FIRST, FAIR_SHARE
                          
        preemption_policy: One of NONE, PRIORITY_BASED, DEADLINE_BASED, RESOURCE_BASED
    
    Returns:
        dict with keys: scheduled_tasks, makespan, total_tardiness, critical_path,
                       deadline_violations, unscheduled_tasks, warnings
    """
    pass
```

## Examples

### Example 1: Single Worker, Three Tasks

```python
result = schedule_tasks(
    tasks=[
        {'task_id': 't1', 'priority': 5, 'duration': 10},
        {'task_id': 't2', 'priority': 3, 'duration': 5},
        {'task_id': 't3', 'priority': 7, 'duration': 8},
    ],
    workers=[{'worker_id': 'w1'}]
)
# t3 (priority 7) runs first: 0-8
# t1 (priority 5) runs second: 8-18
# t2 (priority 3) runs last: 18-23
# makespan = 23
```

### Example 2: Two Workers, Four Tasks

```python
result = schedule_tasks(
    tasks=[
        {'task_id': 't1', 'priority': 5, 'duration': 10},
        {'task_id': 't2', 'priority': 5, 'duration': 10},
        {'task_id': 't3', 'priority': 5, 'duration': 10},
        {'task_id': 't4', 'priority': 5, 'duration': 10},
    ],
    workers=[{'worker_id': 'w1'}, {'worker_id': 'w2'}]
)
# t1 -> w1 [0-10], t2 -> w2 [0-10]
# t3 -> w1 [10-20], t4 -> w2 [10-20]
# makespan = 20
```

### Example 3: Deadline Violations

```python
result = schedule_tasks(
    tasks=[
        {'task_id': 't1', 'priority': 5, 'duration': 10, 'deadline': 5},
    ],
    workers=[{'worker_id': 'w1'}]
)
# Task ends at 10, deadline is 5
# deadline_violations = [{'task_id': 't1', 'tardiness': 5}]
```

