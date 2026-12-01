from datetime import datetime

from airflow.decorators import dag
from airflow.operators.empty import EmptyOperator


from cosmos import DbtTaskGroup, ProjectConfig, RenderConfig
from cosmos.constants import TestBehavior

from include.profiles import airflow_db
from include.constants import jaffle_shop_path, venv_execution_config


@dag(
    schedule_interval="@daily",
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=["simple"],
)
def simple_task_group() -> None:
    """
    The simplest example of using Cosmos to render a dbt project as a TaskGroup.
    """
    pre_dbt = EmptyOperator(task_id="pre_dbt")

    jaffle_shop = DbtTaskGroup(
        group_id="my_jaffle_shop_project",
        project_config=ProjectConfig(jaffle_shop_path),
        profile_config=airflow_db,
        execution_config=venv_execution_config,
        # run each model and its tests in one `dbt build` task instead of separate run/test tasks;
        # tests with several parents (orders -> customers relationship) get their own task after all of them
        render_config=RenderConfig(
            test_behavior=TestBehavior.BUILD,
            should_detach_multiple_parents_tests=True,
        ),
    )

    post_dbt = EmptyOperator(task_id="post_dbt")

    pre_dbt >> jaffle_shop >> post_dbt


simple_task_group()
