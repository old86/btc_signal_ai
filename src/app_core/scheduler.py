"""
Background Task Scheduler.

This module initializes and manages scheduled jobs for the application,
such as fetching data periodically, running model training, etc.
It uses APScheduler to handle job scheduling.

The scheduler can be started along with the main application.
"""
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor, ProcessPoolExecutor

from src.app_core.logger import logger
from src.app_core.config import settings
# Example job import
# from src.data_modules.fetchers.stock_data_fetcher import fetch_all_daily_stock_data

# --- Job Definitions ---
# Define your scheduled job functions here.
# For CPU-bound tasks, it's better to run them in a ProcessPoolExecutor.
# For I/O-bound tasks, the default ThreadPoolExecutor is fine.

async def example_io_bound_job():
    """An example of a scheduled I/O-bound task."""
    logger.info("Executing example I/O-bound job...")
    # e.g., await fetch_all_daily_stock_data()
    await asyncio.sleep(5) # Simulate async work
    logger.info("Finished example I/O-bound job.")

def example_cpu_bound_job():
    """An example of a scheduled CPU-bound task."""
    logger.info("Executing example CPU-bound job...")
    # e.g., run a complex calculation or a small model update
    sum = 0
    for i in range(10_000_000):
        sum += i
    logger.info(f"Finished example CPU-bound job with result: {sum}")


# --- Scheduler Configuration ---

# Job stores define where jobs are stored.
# SQLAlchemyJobStore allows jobs to persist across application restarts.
jobstores = {
    'default': SQLAlchemyJobStore(url=settings.database.database_url)
}

# Executors define how jobs are run (in threads or processes).
executors = {
    'default': ThreadPoolExecutor(20),  # For I/O-bound tasks
    'processpool': ProcessPoolExecutor(5) # For CPU-bound tasks
}

job_defaults = {
    'coalesce': False,
    'max_instances': 3
}

# Initialize the scheduler
scheduler = AsyncIOScheduler(
    jobstores=jobstores,
    executors=executors,
    job_defaults=job_defaults,
    timezone="UTC",
)

def setup_scheduler_jobs():
    """
    Adds all scheduled jobs to the scheduler instance.
    This function should be called on application startup.
    """
    logger.info("Setting up scheduled jobs...")

    # Add jobs here
    scheduler.add_job(
        example_io_bound_job,
        'interval',
        minutes=30,
        id='io_job_1',
        replace_existing=True
    )

    scheduler.add_job(
        example_cpu_bound_job,
        'cron',
        day_of_week='mon-fri',
        hour=23,
        minute=30,
        id='cpu_job_1',
        replace_existing=True,
        executor='processpool'
    )

    logger.info("Scheduled jobs set up successfully.")
    if scheduler.get_jobs():
        logger.info("Current jobs in scheduler:")
        for job in scheduler.get_jobs():
            logger.info(f"- Job: {job.id}, Trigger: {job.trigger}, Next Run: {job.next_run_time}")


# To integrate with FastAPI, you would call these in the lifespan manager:
#
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     setup_scheduler_jobs()
#     scheduler.start()
#     yield
#     scheduler.shutdown()
#
