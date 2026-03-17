import docker
import os
import json

from home.models.dockers import DockerContainer
from docker.errors import NotFound, APIError


def create_container(docker_container: DockerContainer):
    docker_client = docker.from_env()
    docker_client.containers.run(docker_container.model_dump())
    
def stop_container(name: str):
    docker_client = docker.from_env()
    container = docker_client.containers.get(name)
    container.stop()
    container.remove()