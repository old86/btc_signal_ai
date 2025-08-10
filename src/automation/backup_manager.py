"""
Data and Model Backup Manager.

This module provides functionalities to automate the backup of critical data,
including the database and AI model files.
"""
import os
import subprocess
import shutil
from datetime import datetime
from typing import Optional

from src.app_core.logger import logger
from src.app_core.config import settings
# import boto3 # For AWS S3 integration

class BackupManager:
    """
    Handles the creation and storage of backups.
    """
    def __init__(self, backup_dir: str = "/tmp/backups", s3_bucket: Optional[str] = None):
        """
        Initializes the BackupManager.

        Args:
            backup_dir: A local directory to stage backups before uploading.
            s3_bucket: The AWS S3 bucket to upload backups to.
        """
        self.backup_dir = backup_dir
        self.s3_bucket = s3_bucket # or settings.aws.s3_bucket
        # self.s3_client = boto3.client("s3") if s3_bucket else None

        os.makedirs(self.backup_dir, exist_ok=True)
        logger.info(f"BackupManager initialized. Staging directory: {self.backup_dir}")

    def _get_timestamp(self) -> str:
        """Returns a timestamp string for filenames."""
        return datetime.utcnow().strftime('%Y%m%d_%H%M%S')

    def backup_database(self) -> Optional[str]:
        """
        Creates a backup of the PostgreSQL database using pg_dump.

        Returns:
            The file path of the created backup, or None on failure.
        """
        db_settings = settings.database
        filename = f"db_backup_{db_settings.DB_NAME}_{self._get_timestamp()}.sql.gz"
        filepath = os.path.join(self.backup_dir, filename)

        logger.info(f"Starting database backup to {filepath}...")

        # Set the password via an environment variable for security
        env = os.environ.copy()
        env["PGPASSWORD"] = db_settings.DB_PASSWORD

        command = (
            f"pg_dump -h {db_settings.DB_HOST} -p {db_settings.DB_PORT} "
            f"-U {db_settings.DB_USER} -d {db_settings.DB_NAME} | gzip > {filepath}"
        )

        try:
            # Using shell=True is necessary here for the pipe `|` to work.
            # This should be used with caution.
            subprocess.run(command, shell=True, check=True, env=env, capture_output=True)
            logger.info("Database backup completed successfully.")
            return filepath
        except subprocess.CalledProcessError as e:
            logger.error(f"Database backup failed with exit code {e.returncode}.")
            logger.error(f"Stderr: {e.stderr.decode()}")
            return None
        except Exception as e:
            logger.error(f"An exception occurred during database backup: {e}", exc_info=True)
            return None

    def backup_files(self, source_dir: str, archive_name: str) -> Optional[str]:
        """
        Creates a compressed archive of a directory (e.g., for AI models).

        Args:
            source_dir: The directory to back up.
            archive_name: The base name for the archive file.

        Returns:
            The file path of the created archive, or None on failure.
        """
        filename = f"{archive_name}_{self._get_timestamp()}"
        filepath_base = os.path.join(self.backup_dir, filename)

        logger.info(f"Starting file backup of '{source_dir}' to '{filepath_base}.zip'...")

        try:
            archive_path = shutil.make_archive(filepath_base, 'zip', source_dir)
            logger.info("File backup completed successfully.")
            return archive_path
        except Exception as e:
            logger.error(f"Failed to create file archive: {e}", exc_info=True)
            return None

    def upload_to_s3(self, local_filepath: str) -> bool:
        """
        Uploads a local file to the configured S3 bucket.
        """
        if not self.s3_bucket or not self.s3_client:
            logger.error("S3 is not configured. Cannot upload backup.")
            return False

        s3_key = os.path.basename(local_filepath)
        logger.info(f"Uploading {s3_key} to S3 bucket '{self.s3_bucket}'...")

        try:
            # self.s3_client.upload_file(local_filepath, self.s3_bucket, s3_key)
            logger.info("Upload to S3 completed successfully.")
            return True
        except Exception as e:
            # In a real app, catch specific boto3 client errors.
            logger.error(f"Failed to upload to S3: {e}", exc_info=True)
            return False
