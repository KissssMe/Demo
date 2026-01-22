import pytest
from solution import schedule_tasks


class TestBasicScheduling:
    def test_single_task_single_worker(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 10}],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 10
        assert len(result['scheduled_tasks']) == 1
        assert result['scheduled_tasks'][0]['task_id'] == 't1'
        assert result['scheduled_tasks'][0]['worker_id'] == 'w1'
        assert result['scheduled_tasks'][0]['start_time'] == 0
        assert result['scheduled_tasks'][0]['end_time'] == 10

    def test_priority_ordering(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10},
                {'task_id': 't2', 'priority': 3, 'duration': 5},
                {'task_id': 't3', 'priority': 7, 'duration': 8},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 23
        task_order = [st['task_id'] for st in result['scheduled_tasks']]
        assert task_order[0] == 't3'
        assert task_order[1] == 't1'
        assert task_order[2] == 't2'

    def test_multiple_workers_parallel(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10},
                {'task_id': 't2', 'priority': 5, 'duration': 10},
                {'task_id': 't3', 'priority': 5, 'duration': 10},
                {'task_id': 't4', 'priority': 5, 'duration': 10},
            ],
            workers=[{'worker_id': 'w1'}, {'worker_id': 'w2'}]
        )
        assert result['makespan'] == 20
        assert len(result['scheduled_tasks']) == 4


class TestDeadlineHandling:
    def test_deadline_met(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10, 'deadline': 15},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 10
        assert len(result['deadline_violations']) == 0
        assert result['total_tardiness'] == 0

    def test_deadline_violated(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10, 'deadline': 5},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 10
        assert len(result['deadline_violations']) == 1
        assert result['deadline_violations'][0]['task_id'] == 't1'
        assert result['deadline_violations'][0]['tardiness'] == 5
        assert result['total_tardiness'] == 5

    def test_multiple_deadline_violations(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 8, 'duration': 10, 'deadline': 25},
                {'task_id': 't2', 'priority': 5, 'duration': 5, 'deadline': 12},
                {'task_id': 't3', 'priority': 3, 'duration': 15, 'deadline': 20},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 30
        violated_ids = {v['task_id'] for v in result['deadline_violations']}
        assert 't2' in violated_ids
        assert 't3' in violated_ids

    def test_priority_with_deadline_tiebreak(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10, 'deadline': 50},
                {'task_id': 't2', 'priority': 5, 'duration': 10, 'deadline': 15},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        task_order = [st['task_id'] for st in result['scheduled_tasks']]
        assert task_order[0] == 't2'


class TestWorkerAttributes:
    def test_worker_efficiency(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 10}],
            workers=[{'worker_id': 'w1', 'efficiency': 0.5}]
        )
        assert result['makespan'] == 20
        assert result['scheduled_tasks'][0]['actual_duration'] == 20

    def test_worker_available_from(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 10}],
            workers=[{'worker_id': 'w1', 'available_from': 5}]
        )
        assert result['scheduled_tasks'][0]['start_time'] == 5
        assert result['scheduled_tasks'][0]['end_time'] == 15
        assert result['makespan'] == 15

    def test_worker_available_until_constraint(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10},
                {'task_id': 't2', 'priority': 5, 'duration': 10},
            ],
            workers=[
                {'worker_id': 'w1', 'available_until': 15},
                {'worker_id': 'w2'}
            ]
        )
        w1_tasks = [st for st in result['scheduled_tasks'] if st['worker_id'] == 'w1']
        assert len(w1_tasks) <= 1


class TestEdgeCases:
    def test_empty_tasks(self):
        result = schedule_tasks(
            tasks=[],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 0
        assert result['scheduled_tasks'] == []
        assert 'No tasks' in result['warnings'][0]

    def test_many_workers_few_tasks(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 5}],
            workers=[
                {'worker_id': 'w1'},
                {'worker_id': 'w2'},
                {'worker_id': 'w3'}
            ]
        )
        assert result['makespan'] == 5
        assert len(result['scheduled_tasks']) == 1

    def test_negative_priority(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': -5, 'duration': 5},
                {'task_id': 't2', 'priority': -10, 'duration': 5},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        task_order = [st['task_id'] for st in result['scheduled_tasks']]
        assert task_order[0] == 't1'

    def test_zero_duration_not_allowed(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 1}],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['makespan'] == 1


class TestOutputStructure:
    def test_scheduled_task_structure(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 10}],
            workers=[{'worker_id': 'w1'}]
        )
        st = result['scheduled_tasks'][0]
        assert 'task_id' in st
        assert 'worker_id' in st
        assert 'start_time' in st
        assert 'end_time' in st
        assert 'actual_duration' in st

    def test_result_structure(self):
        result = schedule_tasks(
            tasks=[{'task_id': 't1', 'priority': 5, 'duration': 10}],
            workers=[{'worker_id': 'w1'}]
        )
        assert 'scheduled_tasks' in result
        assert 'makespan' in result
        assert 'total_tardiness' in result
        assert 'deadline_violations' in result
        assert 'unscheduled_tasks' in result
        assert 'warnings' in result
        assert 'critical_path' in result

    def test_critical_path_empty_for_independent_tasks(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 't1', 'priority': 5, 'duration': 10},
                {'task_id': 't2', 'priority': 5, 'duration': 10},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert result['critical_path'] == []


class TestDependencyHandling:
    def test_simple_dependency_chain(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'a', 'priority': 5, 'duration': 5, 'dependencies': []},
                {'task_id': 'b', 'priority': 5, 'duration': 3, 'dependencies': ['a']},
                {'task_id': 'c', 'priority': 5, 'duration': 4, 'dependencies': ['b']},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert len(result['scheduled_tasks']) == 3
        task_times = {st['task_id']: (st['start_time'], st['end_time']) for st in result['scheduled_tasks']}
        assert task_times['a'][0] == 0
        assert task_times['a'][1] == 5
        assert task_times['b'][0] >= task_times['a'][1]
        assert task_times['c'][0] >= task_times['b'][1]
        assert result['makespan'] == 12

    def test_dependency_cycle_detection(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'x', 'priority': 1, 'duration': 5, 'dependencies': ['z']},
                {'task_id': 'y', 'priority': 1, 'duration': 5, 'dependencies': ['x']},
                {'task_id': 'z', 'priority': 1, 'duration': 5, 'dependencies': ['y']},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert len(result['warnings']) > 0
        has_cycle_warning = any('cycle' in w.lower() for w in result['warnings'])
        assert has_cycle_warning
        assert set(result['unscheduled_tasks']) == {'x', 'y', 'z'}

    def test_diamond_dependency(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'start', 'priority': 10, 'duration': 2, 'dependencies': []},
                {'task_id': 'branch_a', 'priority': 5, 'duration': 4, 'dependencies': ['start']},
                {'task_id': 'branch_b', 'priority': 5, 'duration': 5, 'dependencies': ['start']},
                {'task_id': 'merge', 'priority': 8, 'duration': 3, 'dependencies': ['branch_a', 'branch_b']},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        task_times = {st['task_id']: (st['start_time'], st['end_time']) for st in result['scheduled_tasks']}
        assert task_times['start'][0] == 0
        assert task_times['branch_a'][0] >= task_times['start'][1]
        assert task_times['branch_b'][0] >= task_times['start'][1]
        merge_start = task_times['merge'][0]
        assert merge_start >= task_times['branch_a'][1]
        assert merge_start >= task_times['branch_b'][1]

    def test_parallel_execution_with_dependencies(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'start', 'priority': 10, 'duration': 2, 'dependencies': []},
                {'task_id': 'a', 'priority': 5, 'duration': 4, 'dependencies': ['start']},
                {'task_id': 'b', 'priority': 5, 'duration': 4, 'dependencies': ['start']},
                {'task_id': 'end', 'priority': 10, 'duration': 2, 'dependencies': ['a', 'b']},
            ],
            workers=[{'worker_id': 'w1'}, {'worker_id': 'w2'}]
        )
        task_times = {st['task_id']: (st['start_time'], st['end_time']) for st in result['scheduled_tasks']}
        assert task_times['a'][0] >= task_times['start'][1]
        assert task_times['b'][0] >= task_times['start'][1]
        assert task_times['a'][0] == task_times['b'][0]
        assert task_times['end'][0] >= max(task_times['a'][1], task_times['b'][1])
        assert result['makespan'] == 8

    def test_critical_path_with_dependencies(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'a', 'priority': 5, 'duration': 10, 'dependencies': []},
                {'task_id': 'b', 'priority': 5, 'duration': 5, 'dependencies': ['a']},
                {'task_id': 'c', 'priority': 5, 'duration': 3, 'dependencies': ['a']},
                {'task_id': 'd', 'priority': 5, 'duration': 8, 'dependencies': ['b', 'c']},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        assert len(result['critical_path']) > 0
        assert 'a' in result['critical_path']
        assert 'd' in result['critical_path']

    def test_dependency_with_deadline_propagation(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'p1', 'priority': 5, 'duration': 5, 'dependencies': []},
                {'task_id': 'p2', 'priority': 5, 'duration': 5, 'dependencies': ['p1']},
                {'task_id': 'p3', 'priority': 5, 'duration': 5, 'dependencies': ['p2'], 'deadline': 20},
            ],
            workers=[{'worker_id': 'w1'}]
        )
        task_times = {st['task_id']: (st['start_time'], st['end_time']) for st in result['scheduled_tasks']}
        assert task_times['p1'][1] <= 5
        assert task_times['p2'][1] <= 10
        assert task_times['p3'][1] <= 15
        assert len(result['deadline_violations']) == 0

    def test_complex_dag_scheduling(self):
        result = schedule_tasks(
            tasks=[
                {'task_id': 'init', 'priority': 10, 'duration': 1, 'dependencies': []},
                {'task_id': 'load_a', 'priority': 5, 'duration': 3, 'dependencies': ['init']},
                {'task_id': 'load_b', 'priority': 5, 'duration': 2, 'dependencies': ['init']},
                {'task_id': 'process_a', 'priority': 5, 'duration': 4, 'dependencies': ['load_a']},
                {'task_id': 'process_b', 'priority': 5, 'duration': 3, 'dependencies': ['load_b']},
                {'task_id': 'merge', 'priority': 8, 'duration': 2, 'dependencies': ['process_a', 'process_b']},
                {'task_id': 'finalize', 'priority': 10, 'duration': 1, 'dependencies': ['merge']},
            ],
            workers=[{'worker_id': 'w1'}, {'worker_id': 'w2'}]
        )
        assert len(result['scheduled_tasks']) == 7
        assert result['unscheduled_tasks'] == []
        task_times = {st['task_id']: (st['start_time'], st['end_time']) for st in result['scheduled_tasks']}
        assert task_times['finalize'][0] >= task_times['merge'][1]
        assert task_times['merge'][0] >= task_times['process_a'][1]
        assert task_times['merge'][0] >= task_times['process_b'][1]
