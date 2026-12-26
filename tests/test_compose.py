"""Offline checks for the local Docker Compose stack.

These tests parse docker-compose.yml. They do not start containers, pull
images, or need Docker to be installed.
"""

from __future__ import annotations

import os

import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPOSE_PATH = os.path.join(REPO_ROOT, "docker-compose.yml")

REQUIRED_SERVICES = (
    "postgres",
    "sqlserver",
    "sqlserver-init",
    "airflow-init",
    "airflow-webserver",
    "airflow-scheduler",
)


def _load_compose() -> dict:
    with open(COMPOSE_PATH, encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    assert isinstance(data, dict), "docker-compose.yml must parse to a mapping"
    return data


def _service_image(service: dict) -> str | None:
    image = service.get("image")
    return image if isinstance(image, str) else None


def test_compose_file_parses_and_lists_required_services():
    data = _load_compose()
    services = data.get("services")
    assert isinstance(services, dict), "compose file must define services"
    missing = [name for name in REQUIRED_SERVICES if name not in services]
    assert not missing, f"missing compose services: {missing}"


def test_compose_images_are_pinned():
    data = _load_compose()
    for name, service in data["services"].items():
        image = _service_image(service)
        if image is None:
            continue
        assert ":" in image, f"{name} image {image!r} has no tag"
        tag = image.rsplit(":", 1)[1]
        assert tag != "latest", f"{name} uses the floating latest tag: {image}"


def test_airflow_services_mount_dags_and_db_package():
    data = _load_compose()
    for name in ("airflow-webserver", "airflow-scheduler"):
        volumes = data["services"][name].get("volumes") or []
        joined = " ".join(str(item) for item in volumes)
        assert "./dags:/opt/airflow/dags" in joined, f"{name} does not mount dags/"
        assert "./db:/opt/airflow/db" in joined, f"{name} does not mount db/"


def test_mssql_connection_is_configured_for_the_sql_examples():
    data = _load_compose()
    env = data["services"]["airflow-scheduler"].get("environment") or {}
    uri = env.get("AIRFLOW_CONN_MY_MSSQL_CONN", "")
    assert uri.startswith("mssql+pyodbc://"), uri
    assert "sqlserver:1433/airflow_demo" in uri
    assert "ODBC+Driver+18+for+SQL+Server" in uri
