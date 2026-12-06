"""
/features/router.py

This file applies all the feature routers to the main app.
"""

# Importing the necessary modules 
from fastapi import APIRouter

# Importing from local modules
from features.auth.router import auth_router

# Creating a router for the features
router = APIRouter()

# Including the feature routers
router.include_router(auth_router)
