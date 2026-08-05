# E-Commerce ETL Pipeline using Apache Airflow

## Overview

This project implements an automated ETL (Extract, Transform, Load) pipeline for processing e-commerce order data using Apache Airflow and MySQL inside Docker containers.

The pipeline:

- Generates synthetic e-commerce order data
- Validates and transforms records
- Loads valid records into MySQL
- Stores invalid records separately
- Automates execution using Apache Airflow

---

# Technologies Used

- Python 3.11
- Apache Airflow 2.9.3
- MySQL 8.0
- Docker & Docker Compose
- Pandas
- Faker
- mysql-connector-python

---

# Project Structure

```
ecommerce-etl-pipeline/
│
├── dags/
│   └── ecommerce_etl.py
│
├── data/
│
├── etl_scripts/
│   ├── data_generator.py
│   ├── transform_logic.py
│   └── loader.py
│
├── logs/
│
├── sql/
│   └── create_tables.sql
│
├── Dockerfile.etl
├── docker-compose.yml
├── requirements.txt
├── .env
└── README.md
```

---

# Prerequisites

Install:

- Docker Desktop
- Git

Ensure Docker Desktop is running before executing the commands.

---

# Clone Repository

```bash
git clone <repository-url>
cd ecommerce-etl-pipeline
```

---

# Build Docker Images

```bash
docker compose build
```

---

# Start Containers

```bash
docker compose up -d
```

Verify:

```bash
docker compose ps
```

Expected containers:

- mysql
- airflow-webserver
- airflow-scheduler

---

# Airflow Login

Open:

```
http://localhost:8080
```

Username

```
admin
```

Password

```
admin
```

---

# Database Details

Host

```
localhost
```

Port

```
3307
```

Database

```
ecommerce_data
```

Root User

```
root
```

Root Password

```
Defined in .env as MYSQL_ROOT_PASSWORD
```

---

# Verify MySQL

```bash
docker exec -it mysql mysql -u root -p
```

Enter the root password.

Use database

```sql
USE ecommerce_data;
```

View tables

```sql
SHOW TABLES;
```

---

# Run the ETL Pipeline

## Option 1 (Recommended)

Trigger the DAG from the Airflow UI.

Open:

```
http://localhost:8080
```

Enable the DAG.

Click

```
Trigger DAG
```

Wait approximately 30 seconds.

---

## Option 2 (Manual)

Generate sample data

```bash
docker exec -it airflow-webserver python /opt/airflow/etl_scripts/data_generator.py
```

Run ETL

```bash
docker exec -it airflow-webserver python /opt/airflow/etl_scripts/loader.py
```

---

# Verify Data

Login to MySQL

```bash
docker exec -it mysql mysql -u root -p
```

```sql
USE ecommerce_data;
```

Check records

```sql
SELECT COUNT(*) FROM raw_orders;

SELECT COUNT(*) FROM fact_orders;

SELECT COUNT(*) FROM error_records;
```

---

# Useful Commands

## Check running containers

```bash
docker compose ps
```

---

## View logs

Webserver

```bash
docker compose logs airflow-webserver
```

Scheduler

```bash
docker compose logs airflow-scheduler
```

MySQL

```bash
docker compose logs mysql
```

---

## List DAGs

```bash
docker exec -it airflow-webserver airflow dags list
```

---

## Restart containers

```bash
docker compose restart
```

---

## Stop containers

```bash
docker compose down
```

---

## Remove everything

```bash
docker compose down -v
```

---

## Rebuild from scratch

```bash
docker compose down -v

docker compose build --no-cache

docker compose up -d
```

---

# Expected Workflow

1. Generate order data.
2. Validate records.
3. Transform records.
4. Load valid records into fact_orders.
5. Store invalid records in error_records.
6. Schedule execution using Apache Airflow.

---

# Output Tables

- raw_orders
- fact_orders
- error_records

---
