from pydantic import BaseModel

class ShareRequest(BaseModel):
    username: str
    permission_level: str = "read"
