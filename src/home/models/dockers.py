from pydantic import BaseModel
from enum import StrEnum, auto

class Mode(StrEnum):
    'rw' = auto()
    'w' = auto()
    'r' = auto()

class Base(BaseModel):
    bind: str
    mode: Mode

class Volume(BaseModel):
    base: Base

class DockerContainer(BaseModel):
    image: str
    volumes: dict[Volume]
    ports: dict[str, str]
    name: str
    detach: bool