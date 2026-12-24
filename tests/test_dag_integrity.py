"""Integrity checks for the tutorial DAGs.

These tests never open a database connection. They only assert that every
file in ``dags/`` parses, that the four expected DAG ids are present, and
that each DAG has at least one task with catchup disabled.
"""

import pytest

EXPECTED_DAG_IDS = (
    "basic_dag_tutorial",
    "basic_dag_tutorial_decorators",
    "basic_dag04",
    "basic_dag04_xcom_demo",
)


def test_no_import_errors(dagbag):
    """A syntax or import error in any DAG file should fail the build."""
    assert not dagbag.import_errors, f"DAG import errors: {dagbag.import_errors}"


@pytest.mark.parametrize("dag_id", EXPECTED_DAG_IDS)
def test_expected_dag_is_loaded(dagbag, dag_id):
    assert dag_id in dagbag.dags, f"{dag_id} was not loaded: {sorted(dagbag.dags)}"


@pytest.mark.parametrize("dag_id", EXPECTED_DAG_IDS)
def test_dag_has_tasks_and_catchup_disabled(dagbag, dag_id):
    dag = dagbag.dags[dag_id]
    assert len(dag.tasks) >= 1, f"{dag_id} has no tasks"
    assert dag.catchup is False, f"{dag_id} has catchup enabled"
