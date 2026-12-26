# Airflow Tutorial DAGs

A small, self-contained set of Apache Airflow DAGs that build up from "hello
world" to querying a database and passing results between tasks. Each file is
meant to be read top to bottom.

## Repository layout

```
dags/
  basic_dag_tutorial.py             # one EmptyOperator task, manual trigger
  basic_dag_tutorial_decorators.py  # same DAG with the @dag / @task API
  basic_dag04.py                    # SELECT COUNT(*) then an audit INSERT
  basic_dag04_xcom_demo.py          # rows -> JSON-safe dicts -> XCom
db/
  connection.py                     # engine/session built from an Airflow connection
docker/
  mssql/init.sql                    # demo tables for the SQL examples
tests/
  test_dag_integrity.py             # DagBag parse checks, no database needed
  test_compose.py                   # docker-compose.yml parse checks
Dockerfile                          # Airflow image with ODBC Driver 18
docker-compose.yml                  # Airflow + Postgres + SQL Server
requirements.txt
```

## The examples

**1. dags/basic_dag_tutorial.py** - the anatomy of a DAG file: a `with DAG(...)` block,
an explicit `start_date`, `catchup=False`, and a single `EmptyOperator` task you
trigger by hand from the UI.

**2. dags/basic_dag_tutorial_decorators.py** - the same DAG written with the
TaskFlow API. A value returned from a `@task` function is pushed to XCom
automatically, so wiring tasks together looks like a normal Python call.

**3. dags/basic_dag04.py** - talking to a database. One task runs
`SELECT COUNT(*)`, the next writes an audit row using that count. Credentials
come from an Airflow connection, never from the DAG file.

**4. dags/basic_dag04_xcom_demo.py** - SQLAlchemy `Row` objects are not JSON
serialisable, so this DAG converts them to plain dicts (dates become ISO
strings) before handing them to the next task through XCom. The result set is
capped on purpose: XCom is metadata plumbing, not a data channel.

## A note on DummyOperator

Older versions of this tutorial used `DummyOperator`. It was deprecated in
Airflow 2.4 and removed in Airflow 3; `EmptyOperator`
(`airflow.operators.empty.EmptyOperator`) is the drop-in replacement and is what
these DAGs use.

## Prerequisites

- Apache Airflow 2.7 or newer (developed against 2.9)
- Python 3.9+
- For the SQL examples: `pyodbc`, a system ODBC driver, and
  `apache-airflow-providers-microsoft-mssql`
- An Airflow connection whose id is `my_mssql_conn`

Install the Python dependencies with:

```bash
pip install -r requirements.txt
```

### Connection format

`db/connection.py` builds a SQLAlchemy engine from `Connection.get_uri()`, so the
connection has to carry both the dialect and the ODBC driver name, for example:

```
mssql+pyodbc://user:password@my-server.database.windows.net:1433/my_db?driver=ODBC+Driver+18+for+SQL+Server
```

Store it once with the CLI:

```bash
airflow connections add my_mssql_conn --conn-uri "mssql+pyodbc://..."
```

## Run locally with Docker Compose

The Compose stack starts Airflow 2.9.3, Postgres for Airflow's metadata, and
SQL Server with the demo tables the SQL DAGs query. Image tags are pinned.
The official Airflow image already includes Microsoft ODBC Driver 18; the
first start builds a small extra layer that installs `pyodbc` and the
Microsoft SQL Server provider from `requirements.txt`.

You need Docker Engine and Compose v2, and about 4 GB of free memory. The
SQL Server image is `linux/amd64`; on Apple Silicon, Docker Desktop runs it
under emulation.

From the repository root:

```bash
docker compose up --build
```

When the webserver is healthy, open [http://localhost:8080](http://localhost:8080)
and sign in with username `airflow` and password `airflow`. The four tutorial
DAGs are unpaused. Trigger any of them from the UI and read the task logs.

Stop the stack with:

```bash
docker compose down
```

To also delete the Postgres and SQL Server volumes:

```bash
docker compose down --volumes
```

### How the SQL connection is created

`docker-compose.yml` sets `AIRFLOW_CONN_MY_MSSQL_CONN`, which Airflow exposes
as the connection id `my_mssql_conn`. The URI is:

```
mssql+pyodbc://sa:AirflowDemo_2024@sqlserver:1433/airflow_demo?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes&Encrypt=yes
```

Those values are local demo defaults for the Compose network (`sa` /
`AirflowDemo_2024`, database `airflow_demo`). They are not production
credentials. On startup, `sqlserver-init` creates `dbo.demo_events` and
`dbo.demo_audit` from `docker/mssql/init.sql`. SQL Server is also published
on `localhost:1433` if you want to inspect the tables with another client.

On Linux, `airflow-init` makes `./logs` writable by uid `50000`. Export
`AIRFLOW_UID=$(id -u)` before `docker compose up` if you want those files
owned by your user.

## Running the examples without Docker

```bash
export AIRFLOW_HOME="$(pwd)"
airflow standalone
```

Airflow picks up the `dags/` folder, and the `db` package sits next to it on the
Python path. You still need the `my_mssql_conn` connection and the demo tables
before the SQL DAGs can succeed. Trigger a DAG from the UI and read the task
logs - every example prints what it did.

## Tests

DagBag integrity tests load every file in `dags/` and check that the four
tutorial DAG ids parse with no import errors. They do not need SQL Server, an
ODBC connection, or network access. A second set of tests parses
`docker-compose.yml` and checks that the Airflow services mount `dags/` and
`db/`, that image tags are pinned, and that `my_mssql_conn` is configured.
Those checks do not start containers or pull images.

```bash
pip install -r requirements.txt pytest
export AIRFLOW_HOME="$(mktemp -d)"
export PYTHONPATH="$(pwd)"
pytest tests
```

GitHub Actions runs the same tests on pull requests and on pushes to `main`.
See `.github/workflows/ci.yml`.

## Helper API

```python
from db.connection import get_engine, get_session, session_scope

with session_scope() as session:  # commits on success, rolls back on error
    rows = session.execute(...)
```

## License

MIT - see [LICENSE](LICENSE).
