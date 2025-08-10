"""
Deployment Automation Scripts.

This module contains functions to automate deployment-related tasks.
These functions can be called from a CI/CD pipeline or a Makefile.
"""
import subprocess
import shlex
from typing import Optional

from src.app_core.logger import logger
from src.app_core.config import settings

class Deployer:
    """
    A class that encapsulates deployment logic.
    """
    def __init__(self, image_name: str, image_tag: str, registry: Optional[str] = None):
        """
        Initializes the Deployer.

        Args:
            image_name: The name of the Docker image.
            image_tag: The tag for the Docker image (e.g., version or git hash).
            registry: The Docker registry to push to (e.g., 'docker.io/myuser').
        """
        self.image_name = image_name
        self.image_tag = image_tag
        self.registry = registry
        self.full_image_name = f"{self.registry}/{self.image_name}:{self.image_tag}" if self.registry else f"{self.image_name}:{self.image_tag}"
        logger.info(f"Deployer initialized for image: {self.full_image_name}")

    def _run_command(self, command: str) -> bool:
        """A helper to run a shell command and log its output."""
        logger.info(f"Executing command: {command}")
        try:
            # Using shlex.split to handle command arguments safely.
            process = subprocess.Popen(
                shlex.split(command),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8'
            )

            # Log output in real-time
            for line in iter(process.stdout.readline, ''):
                logger.debug(line.strip())

            process.wait()

            if process.returncode == 0:
                logger.info(f"Command executed successfully.")
                return True
            else:
                logger.error(f"Command failed with exit code {process.returncode}.")
                return False
        except Exception as e:
            logger.error(f"An exception occurred while running command: {e}", exc_info=True)
            return False

    def build_docker_image(self, dockerfile_path: str = ".") -> bool:
        """Builds the Docker image."""
        command = f"docker build -t {self.full_image_name} -f {dockerfile_path}/Dockerfile {dockerfile_path}"
        return self._run_command(command)

    def push_docker_image(self) -> bool:
        """Pushes the Docker image to a registry."""
        if not self.registry:
            logger.error("Docker registry is not configured. Cannot push image.")
            return False
        command = f"docker push {self.full_image_name}"
        return self._run_command(command)

    def deploy_to_kubernetes(self, deployment_name: str, namespace: str = "default") -> bool:
        """Deploys the new image to a Kubernetes cluster by updating a deployment."""
        command = f"kubectl set image deployment/{deployment_name} {self.image_name}={self.full_image_name} -n {namespace}"
        return self._run_command(command)

    def run_full_deployment(self) -> bool:
        """Runs the full build, push, and deploy sequence."""
        logger.info("Starting full deployment sequence...")
        if self.build_docker_image() and self.push_docker_image() and self.deploy_to_kubernetes(f"{self.image_name}-deployment"):
            logger.info("Full deployment sequence completed successfully.")
            return True
        else:
            logger.error("Full deployment sequence failed.")
            return False
