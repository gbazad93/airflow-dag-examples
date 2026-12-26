-- Demo schema for dags/basic_dag04.py and dags/basic_dag04_xcom_demo.py.
-- Safe to run more than once: objects are created only when missing.

IF DB_ID(N'airflow_demo') IS NULL
BEGIN
    CREATE DATABASE airflow_demo;
END
GO

USE airflow_demo;
GO

IF OBJECT_ID(N'dbo.demo_events', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.demo_events (
        event_id INT IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        event_name NVARCHAR(100) NOT NULL,
        event_date DATE NOT NULL
    );

    INSERT INTO dbo.demo_events (event_name, event_date)
    VALUES
        (N'signup', '2024-01-10'),
        (N'purchase', '2024-02-03'),
        (N'refund', '2024-03-21'),
        (N'support_ticket', '2024-04-02');
END
GO

IF OBJECT_ID(N'dbo.demo_audit', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.demo_audit (
        audit_id INT IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        source_table NVARCHAR(128) NOT NULL,
        row_count INT NOT NULL,
        checked_at DATETIME2 NOT NULL
    );
END
GO
