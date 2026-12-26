# Local demo image: official Airflow 2.9.3 already includes unixODBC and
# Microsoft ODBC Driver 18. This layer adds the Python packages the SQL DAGs use.
FROM apache/airflow:2.9.3-python3.11

COPY requirements.txt /requirements.txt
# Keep Airflow on the image version; constraints match apache/airflow:2.9.3-python3.11.
RUN pip install --no-cache-dir \
        "apache-airflow==${AIRFLOW_VERSION}" \
        -r /requirements.txt \
        --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-3.11.txt"
