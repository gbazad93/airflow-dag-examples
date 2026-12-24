"""Shared DagBag loader for the offline integrity suite.

The SQL DAGs import ``db.connection`` at parse time, so the repository root
has to be on ``sys.path``. Loading the bag does not open a database
connection, talk to SQL Server, or need network access.
"""

import os
import sys
import tempfile

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAGS_FOLDER = os.path.join(REPO_ROOT, "dags")

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

# Keep Airflow's sqlite metadata and config out of the checkout.
os.environ.setdefault("AIRFLOW_HOME", tempfile.mkdtemp(prefix="airflow-home-"))
os.environ.setdefault("AIRFLOW__CORE__LOAD_EXAMPLES", "False")
os.environ.setdefault("AIRFLOW__CORE__UNIT_TEST_MODE", "True")

from airflow.models import DagBag  # noqa: E402  (AIRFLOW_HOME must be set first)


@pytest.fixture(scope="session")
def dagbag():
    return DagBag(dag_folder=DAGS_FOLDER, include_examples=False)
