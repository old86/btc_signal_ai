"""
Automation Package.

This package contains modules for automating operational tasks such as
deployment, backups, and CI/CD workflows.
"""
# This file makes the 'automation' directory a Python package.

from .deployment_scripts import Deployer
from .backup_manager import BackupManager
