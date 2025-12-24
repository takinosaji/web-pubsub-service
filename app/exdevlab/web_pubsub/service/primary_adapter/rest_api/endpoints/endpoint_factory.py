from typing import Callable
from fastapi import APIRouter

type RestApiEndpointFactory = Callable[[APIRouter], None] # TODO: Add railway and proper error handling