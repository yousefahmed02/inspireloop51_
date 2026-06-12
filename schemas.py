from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime


# ════════════════════════════════════════════
#  USER SCHEMAS
# ════════════════════════════════════════════

class UserCreate(BaseModel):
    name:     str
    username: str
    email:    str
    password: str
    plan:     Optional[str] = "free_trial"


class UserUpdate(BaseModel):
    name:        Optional[str]  = None
    bio:         Optional[str]  = None
    profile_pic: Optional[str]  = None   # base64 DATA URL


class UserOut(BaseModel):
    id:          int
    name:        str
    username:    str
    email:       str
    profile_pic: Optional[str] = None
    bio:         Optional[str] = None
    is_admin:    bool
    plan:        str
    created_at:  datetime

    class Config:
        from_attributes = True


class UserOutMin(BaseModel):
    """Minimal user info embedded in posts, comments, loops."""
    id:          int
    name:        str
    username:    str
    profile_pic: Optional[str] = None

    class Config:
        from_attributes = True


# ════════════════════════════════════════════
#  AUTH SCHEMAS
# ════════════════════════════════════════════

class LoginRequest(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type:   str = "bearer"


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token:        str
    new_password: str


# ════════════════════════════════════════════
#  LOOP SCHEMAS
# ════════════════════════════════════════════

class LoopCreate(BaseModel):
    title:    str             = "Working on it"
    status:   str             = "active"
    progress: int             = 0


class LoopUpdate(BaseModel):
    title:    Optional[str]  = None
    status:   Optional[str]  = None
    progress: Optional[int]  = None


class LoopOut(BaseModel):
    id:         int
    post_id:    int
    title:      str
    status:     str
    progress:   int
    user:       UserOutMin
    created_at: datetime

    class Config:
        from_attributes = True


# ════════════════════════════════════════════
#  POST SCHEMAS
# ════════════════════════════════════════════

class PostCreate(BaseModel):
    text:     str
    category: str             = "Uncategorized"
    type:     str             = "Offer"


class PostUpdate(BaseModel):
    text:     Optional[str]  = None
    category: Optional[str]  = None
    type:     Optional[str]  = None


class PostOut(BaseModel):
    id:         int
    text:       str
    category:   str
    type:       str
    author:     UserOutMin
    like_count: int
    liked:      bool          = False
    loops:      List[LoopOut] = []
    created_at: datetime

    class Config:
        from_attributes = True


# ════════════════════════════════════════════
#  COMMENT SCHEMAS
# ════════════════════════════════════════════

class CommentCreate(BaseModel):
    text: str


class CommentUpdate(BaseModel):
    text: str


class CommentOut(BaseModel):
    id:         int
    text:       str
    author:     UserOutMin
    created_at: datetime

    class Config:
        from_attributes = True


# ════════════════════════════════════════════
#  PROJECT SCHEMAS
# ════════════════════════════════════════════

class ProjectSectionCreate(BaseModel):
    type:    str            = "paragraph"   # heading|paragraph|image|document|link|divider
    content: Optional[str] = None           # text body or base64 data
    caption: Optional[str] = None           # image/doc label, link display text
    order:   int            = 0


class ProjectSectionUpdate(BaseModel):
    content: Optional[str] = None
    caption: Optional[str] = None
    order:   Optional[int] = None


class ProjectSectionOut(BaseModel):
    id:      int
    type:    str
    content: Optional[str] = None
    caption: Optional[str] = None
    order:   int

    class Config:
        from_attributes = True


class ProjectMemberOut(BaseModel):
    id:           int
    user:         UserOutMin
    inviter:      Optional[UserOutMin] = None
    role:         str
    status:       str                   # pending | accepted | declined
    message:      Optional[str] = None
    created_at:   datetime
    responded_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProjectCreate(BaseModel):
    title:       str
    tagline:     Optional[str] = None
    cover_image: Optional[str] = None   # base64 DATA URL
    status:      str            = "active"


class ProjectUpdate(BaseModel):
    title:       Optional[str] = None
    tagline:     Optional[str] = None
    cover_image: Optional[str] = None
    status:      Optional[str] = None


class ProjectOut(BaseModel):
    id:          int
    title:       str
    tagline:     Optional[str]              = None
    cover_image: Optional[str]              = None
    status:      str
    owner:       UserOutMin
    members:     List[ProjectMemberOut]     = []
    sections:    List[ProjectSectionOut]    = []
    created_at:  datetime
    updated_at:  Optional[datetime]        = None

    class Config:
        from_attributes = True


class ProjectInvite(BaseModel):
    username: str
    message:  Optional[str] = None


class InviteResponse(BaseModel):
    accept: bool   # True = accept, False = decline
