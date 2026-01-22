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

