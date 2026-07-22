from pydantic import BaseModel


class TechnicianCreate(BaseModel):
    matricule: str
    name: str
    password: str
    role: str = "technician"


class TechnicianOut(BaseModel):
    id: int
    matricule: str
    name: str
    role: str

    model_config = {"from_attributes": True}
