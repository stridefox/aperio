# features/research/router.py
# API routes (FastAPI router) for the 'research' feature.
from datetime import datetime
from typing import List

from fastapi import APIRouter, Request, status

from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from features.research.dependencies import ActingDB
from features.research.interfaces import ResearchInterface
from features.research.schema.input import AssignUser, CreateResearchProject, UpdateResearchProject
from features.research.schema.response import ProjectPPL, ResearchActResponse
from features.research.services import ResearchService

research_router = APIRouter(prefix = "/research", tags = ["Research"])

research_service: ResearchInterface = ResearchService()
assert isinstance(research_service, ResearchInterface)

req_id = RequestIDGenerator().request_id


@research_router.post("/add", status_code = status.HTTP_201_CREATED, response_model = ResponseModel[ResearchActResponse])
def add_project(body: CreateResearchProject, request: Request, db: ActingDB, request_id: req_id):
    project = body.model_dump()
    project["started_on"] = project["started_on"] or datetime.now()
    project["is_tentative"] = bool(project["is_tentative"])
    project["started_by"] = project["started_by"] or request.state.user_info.user_id
    return research_service.create_research_project(db, request_id, **project)


@research_router.get("/view/all", response_model = ResponseModel[List[ResearchActResponse]])
def list_projects(db: ActingDB, request_id: req_id):
    return research_service.list_research_projects(db, request_id)


@research_router.get("/view/{research_id}", response_model = ResponseModel[ResearchActResponse])
def get_project(research_id: int, db: ActingDB, request_id: req_id):
    return research_service.get_research_project(db, request_id, research_id)


@research_router.put("/update", response_model = ResponseModel[ResearchActResponse])
def update_project(body: UpdateResearchProject, db: ActingDB, request_id: req_id):
    return research_service.update_research_project(db, request_id, body.research_id, body.column_name, body.new_value)


@research_router.delete("/remove/{research_id}", response_model = ResponseModel[ResearchActResponse])
def remove_project(research_id: int, db: ActingDB, request_id: req_id):
    return research_service.delete_research_project(db, request_id, research_id)


@research_router.get("/members/{research_id}", response_model = ResponseModel[ProjectPPL])
def list_members(research_id: int, db: ActingDB, request_id: req_id):
    return research_service.list_user(db, research_id, request_id)


@research_router.post("/members/add", response_model = ResponseModel)
def add_member(body: AssignUser, db: ActingDB, request_id: req_id):
    return research_service.assign_user(db, body.research_id, body.user_id, request_id)


@research_router.delete("/members/remove/{research_id}/{user_id}", response_model = ResponseModel)
def remove_member(research_id: int, user_id: int, db: ActingDB, request_id: req_id):
    return research_service.deassign_user(db, research_id, user_id, request_id)
