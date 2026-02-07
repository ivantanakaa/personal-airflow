from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(
    dag_id='idx_stocks_crawler',
    start_date=datetime(2026, 1, 1),
    schedule='0 18 * * *', 
    catchup=False
) as dag:

    run_script = BashOperator(
        task_id='crawl_idx_stocks',
        bash_command='python /opt/airflow/dags/scripts/idx_stocks_crawler.py',
        dag=dag,
    )