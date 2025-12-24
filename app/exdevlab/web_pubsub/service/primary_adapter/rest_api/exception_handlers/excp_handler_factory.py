from typing import Callable
from fastapi import FastAPI

type RestApiExceptionHandlerFactory = Callable[[FastAPI], None] # TODO: Add railway and proper error handling