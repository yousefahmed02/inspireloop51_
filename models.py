from sqlalchemy import (Column, Integer, String, Boolean, DateTime, Text,
                        ForeignKey, UniqueConstraint)
from sqlalchemy import JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String, nullable=False)
    username        = Column(String, unique=True, index=True, nullable=False)
    email           = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    profile_pic     = Column(Text, nullable=True)       # base64 DATA URL
    bio             = Column(String, nullable=True)
    is_admin        = Column(Boolean, default=False)
    plan            = Column(String, default="free_trial")
    created_at      = Column(DateTime, default=datetime.utcnow)
    is_banned      = Column(Boolean, default=False)
    location     = Column(String,  nullable=True)
    social_links = Column(JSON,    nullable=True)   # {"twitter":"x","github":"y",…}
    skills       = Column(JSON,    nullable=True)   # ["Python","Design",…]
    interests    = Column(JSON,    nullable=True)   # ["AI","Music",…]

    posts    = relationship("Post",    back_populates="author",   cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="author",   cascade="all, delete-orphan")
    loops    = relationship("Loop",    back_populates="user",     cascade="all, delete-orphan")
    likes    = relationship("Like",    back_populates="user",     cascade="all, delete-orphan")
    reset_tokens = relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")
    social_links = Column(Text, nullable=True)   # JSON string

class Follow(Base):
    __tablename__ = "follows"
    id          = Column(Integer, primary_key=True, index=True)
    follower_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    followed_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at  = Column(DateTime, default=datetime.utcnow)

    follower = relationship("User", foreign_keys=[follower_id])
    followed = relationship("User", foreign_keys=[followed_id])

    __table_args__ = (
        UniqueConstraint("follower_id", "followed_id", name="uq_follow"),
    )

class Post(Base):
    __tablename__ = "posts"

    id         = Column(Integer, primary_key=True, index=True)
    text       = Column(Text, nullable=False)
    category   = Column(String, default="Uncategorized")
    type       = Column(String, default="Offer")        # Offer | Request | Project
    author_id  = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    author   = relationship("User",    back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    loops    = relationship("Loop",    back_populates="post", cascade="all, delete-orphan",
                            order_by="Loop.created_at")
    likes    = relationship("Like",    back_populates="post", cascade="all, delete-orphan")


class Loop(Base):
    """
    A Loop is an orbit that any user can create on any post.
    - New post has 0 loops → just a planet.
    - Any user can 'join' (create a loop) to show what they're working on.
    - Progress 0–100, status active/completed/paused.
    - One loop per (user, post) pair.
    """
    __tablename__ = "loops"
    __table_args__ = (
        UniqueConstraint("post_id", "user_id", name="uq_loop_post_user"),
    )

    id         = Column(Integer, primary_key=True, index=True)
    post_id    = Column(Integer, ForeignKey("posts.id",  ondelete="CASCADE"), nullable=False)
    user_id    = Column(Integer, ForeignKey("users.id",  ondelete="CASCADE"), nullable=False)
    title      = Column(String, default="Working on it")
    status     = Column(String, default="active")       # active | completed | paused
    progress   = Column(Integer, default=0)             # 0–100
    created_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("Post", back_populates="loops")
    user = relationship("User", back_populates="loops")


class Comment(Base):
    __tablename__ = "comments"

    id         = Column(Integer, primary_key=True, index=True)
    post_id    = Column(Integer, ForeignKey("posts.id",  ondelete="CASCADE"), nullable=False)
    author_id  = Column(Integer, ForeignKey("users.id",  ondelete="CASCADE"), nullable=False)
    text       = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    post   = relationship("Post",   back_populates="comments")
    author = relationship("User",   back_populates="comments")


class Like(Base):
    __tablename__ = "likes"
    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uq_like_user_post"),
    )

    id      = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id",  ondelete="CASCADE"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id",  ondelete="CASCADE"), nullable=False)

    user = relationship("User", back_populates="likes")
    post = relationship("Post", back_populates="likes")


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token      = Column(String, unique=True, index=True, nullable=False)
    used       = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reset_tokens")


# ═══════════════════════════════════════════════════════════
#  PROJECTS — full collaborative project system
# ═══════════════════════════════════════════════════════════

class Project(Base):
    __tablename__ = "projects"

    id          = Column(Integer, primary_key=True, index=True)
    title       = Column(String,  nullable=False)
    tagline     = Column(String,  nullable=True)          # one-line subtitle
    cover_image = Column(Text,    nullable=True)          # base64 DATA URL
    status      = Column(String,  default="active")       # active | completed | archived
    owner_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    visibility = Column(String, default="public", nullable=False)

    owner    = relationship("User",          foreign_keys=[owner_id])
    members  = relationship("ProjectMember", back_populates="project",
                            cascade="all, delete-orphan",
                            order_by="ProjectMember.created_at")
    sections = relationship("ProjectSection", back_populates="project",
                            cascade="all, delete-orphan",
                            order_by="ProjectSection.order")


class ProjectSection(Base):
    """
    One content block inside a project page.
    type values:
      heading   – large title text
      paragraph – body text (markdown-lite: **bold**, _italic_, newlines)
      image     – base64 DATA URL stored in `content`, optional caption
      document  – file name in `caption`, base64 data in `content`
      link      – URL in `content`, label in `caption`
      divider   – visual separator (no content needed)
    """
    __tablename__ = "project_sections"

    id         = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    type       = Column(String,  nullable=False, default="paragraph")
    content    = Column(Text,    nullable=True)
    caption    = Column(String,  nullable=True)
    order      = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="sections")


class ProjectMember(Base):
    """
    Tracks both accepted collaborators and pending invites.
    status: pending | accepted | declined
    role:   owner   | collaborator
    """
    __tablename__ = "project_members"
    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uq_project_member"),
    )

    id           = Column(Integer, primary_key=True, index=True)
    project_id   = Column(Integer, ForeignKey("projects.id",  ondelete="CASCADE"), nullable=False)
    user_id      = Column(Integer, ForeignKey("users.id",     ondelete="CASCADE"), nullable=False)
    invited_by   = Column(Integer, ForeignKey("users.id",     ondelete="SET NULL"), nullable=True)
    role         = Column(String,  default="collaborator")
    status       = Column(String,  default="pending")    # pending | accepted | declined
    message      = Column(String,  nullable=True)        # invite message
    created_at   = Column(DateTime, default=datetime.utcnow)
    responded_at = Column(DateTime, nullable=True)

    project    = relationship("Project",      back_populates="members")
    user       = relationship("User",         foreign_keys=[user_id])
    inviter    = relationship("User",         foreign_keys=[invited_by])


class CollabRequest(Base):
    """
    Handles inbound collaboration requests from one user to another.
    Can be tied to a specific 'Post' (e.g., responding to a request/offer).
    status: pending | accepted | declined
    """
    __tablename__ = "collab_requests"
    __table_args__ = (
        # Prevents duplicate active requests for the same post between same users
        UniqueConstraint("requester_id", "target_id", "post_id", name="uq_collab_request_limit"),
    )

    id           = Column(Integer, primary_key=True, index=True)
    post_id      = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=True)
    requester_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    target_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    message      = Column(String,  nullable=True)
    status       = Column(String,  default="pending")   # pending | accepted | declined
    created_at   = Column(DateTime, default=datetime.utcnow)
    responded_at = Column(DateTime, nullable=True)

    # Relationships
    requester = relationship("User", foreign_keys=[requester_id])
    target    = relationship("User", foreign_keys=[target_id])
    post      = relationship("Post", foreign_keys=[post_id])

class LoopRequest(Base):
    """
    A request from one user to join a loop on another user's post.
    request_status: pending | accepted | rejected
    loop_status:    active | completed | paused
    """
    __tablename__ = "loop_requests"

    id             = Column(Integer, primary_key=True, index=True)
    post_id        = Column(Integer, ForeignKey("posts.id",  ondelete="CASCADE"), nullable=False)
    requester_id   = Column(Integer, ForeignKey("users.id",  ondelete="CASCADE"), nullable=False)
    title          = Column(String,  default="Working on it")
    loop_status    = Column(String,  default="active")
    progress       = Column(Integer, default=0)
    request_status = Column(String,  default="pending")  # pending | accepted | rejected
    message        = Column(String,  nullable=True)
    created_at     = Column(DateTime, default=datetime.utcnow)
    responded_at   = Column(DateTime, nullable=True)

    requester = relationship("User", foreign_keys=[requester_id])
    post      = relationship("Post", foreign_keys=[post_id])


class Notification(Base):
    """
    Platform notifications (loop requests, accepts, project invites, etc.)
    type: loop_request | loop_accepted | loop_rejected | project_invite | system
    """
    __tablename__ = "notifications"

    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id",         ondelete="CASCADE"), nullable=False)
    sender_id       = Column(Integer, ForeignKey("users.id",         ondelete="SET NULL"), nullable=True)
    type            = Column(String,  nullable=False)
    message         = Column(String,  nullable=False)
    post_id         = Column(Integer, ForeignKey("posts.id",         ondelete="CASCADE"), nullable=True)
    loop_request_id = Column(Integer, ForeignKey("loop_requests.id", ondelete="CASCADE"), nullable=True)
    is_read         = Column(Boolean, default=False)
    created_at      = Column(DateTime, default=datetime.utcnow)

    user         = relationship("User", foreign_keys=[user_id])
    sender       = relationship("User", foreign_keys=[sender_id])
    post         = relationship("Post", foreign_keys=[post_id])
    loop_request = relationship("LoopRequest", foreign_keys=[loop_request_id])





