from typing import Callable
from fastapi import FastAPI

type RestApiMiddlewareFactory = Callable[[FastAPI], None] # TODO: Add railway and proper error handling