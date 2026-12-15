"""
Main FastAPI application for PayAssist AI.

Provides authentication, customer chat, conversation history,
user-specific ticket storage, and health-check endpoints.
"""

import sqlite3
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.auth_store import (
    create_user,
    get_user_by_email,
    initialize_user_database,
)
from app.chat_store import (
    delete_conversation,
    get_chat_history,
    get_messages,
    get_session_owner,
    get_stats,
    initialize_chat_database,
    list_conversations,
    save_exchange,
)
from app.graph.build_graph import build_graph
from app.ticket_store import (
    create_ticket,
    get_all_tickets,
    get_ticket,
    initialize_ticket_database,
)


# --------------------------------------------------
# Application configuration
# --------------------------------------------------

app = FastAPI(
    title="PayAssist AI",
    description="Agentic AI-powered customer support application.",
    version="1.3.0",
)


# --------------------------------------------------
# CORS configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# LangGraph initialization
# --------------------------------------------------

support_graph = build_graph()


# --------------------------------------------------
# Initialize databases
# --------------------------------------------------

initialize_ticket_database()
initialize_user_database()
initialize_chat_database()


# --------------------------------------------------
# Request and response models
# --------------------------------------------------

class RegisterRequest(BaseModel):
    """New account registration request."""

    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    """Account login request."""

    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class ChatRequest(BaseModel):
    """Incoming customer chat request."""

    message: str = Field(
        min_length=1,
        max_length=4000,
        description="Customer's message.",
    )

    session_id: str | None = Field(
        default=None,
        description="Existing conversation session ID.",
    )


class ChatResponse(BaseModel):
    """Response returned to the frontend."""

    session_id: str
    response: str
    route: str | None = None
    reasoning: str | None = None
    kb_sources: list[dict[str, Any]] = Field(default_factory=list)
    ticket: dict[str, Any] | None = None
    escalation: dict[str, Any] | None = None
    timestamp: str


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def public_user(user: dict[str, Any]) -> dict[str, Any]:
    """Return safe user information without password data."""

    return {
        "user_id": user["user_id"],
        "name": user["name"],
        "email": user["email"],
        "created_at": user["created_at"],
    }


def validate_email(email: str) -> bool:
    """Perform basic email address validation."""

    email = email.strip()

    return (
        "@" in email
        and "." in email.split("@")[-1]
        and " " not in email
    )


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/health")
def health_check():
    """Check whether the backend is running."""

    return {
        "status": "healthy",
        "application": "PayAssist AI",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# --------------------------------------------------
# Authentication endpoints
# --------------------------------------------------

@app.post("/auth/register", status_code=201)
def register(request: RegisterRequest):
    """Register a new customer account."""

    name = request.name.strip()
    email = request.email.strip().lower()

    if len(name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid name.",
        )

    if not validate_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address.",
        )

    if get_user_by_email(email):
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    try:
        user = create_user(
            name=name,
            email=email,
            password_hash=hash_password(request.password),
        )

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    token = create_access_token(user["user_id"])

    return {
        "message": "Account created successfully.",
        "access_token": token,
        "token_type": "bearer",
        "user": public_user(user),
    }


@app.post("/auth/login")
def login(request: LoginRequest):
    """Authenticate an existing customer."""

    email = request.email.strip().lower()

    user = get_user_by_email(email)

    if user is None or not verify_password(
        request.password,
        user["password_hash"],
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(user["user_id"])

    return {
        "message": "Login successful.",
        "access_token": token,
        "token_type": "bearer",
        "user": public_user(user),
    }


@app.get("/auth/me")
def get_my_account(
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Return information about the currently authenticated user."""

    return public_user(current_user)


# --------------------------------------------------
# Customer chat endpoint
# --------------------------------------------------

@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Process an authenticated customer's message through LangGraph."""

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    user_id = current_user["user_id"]
    session_id = request.session_id or str(uuid4())

    # Prevent one account from accessing another account's session.
    owner = get_session_owner(session_id)

    if owner is not None and owner != user_id:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found.",
        )

    history = get_chat_history(session_id, user_id, limit=20)

    try:
        result = support_graph.invoke(
            {
                "query": message,
                "session_id": session_id,
                "chat_history": history,
            }
        )

        response_text = result.get("response")

        if not response_text:
            raise RuntimeError(
                "The support workflow returned an empty response."
            )

        # Save generated tickets and associate them with the user.
        ticket_data = result.get("ticket")

        if ticket_data:
            saved_ticket = create_ticket(
                ticket=ticket_data,
                session_id=session_id,
                user_id=user_id,
            )

            ticket_data = saved_ticket

            response_text += (
                "\n\n**Your support ticket has been created successfully.**"
                f"\n\nTicket ID: **{saved_ticket['ticket_id']}**"
                f"\nStatus: **{saved_ticket['status']}**"
                "\nPlease keep this ticket ID for future reference."
            )

        timestamp = save_exchange(
            session_id=session_id,
            user_id=user_id,
            user_message=message,
            assistant_message=response_text,
            route=result.get("route"),
            reasoning=result.get("reasoning"),
            kb_sources=result.get("kb_sources", []),
            ticket_id=(ticket_data or {}).get("ticket_id"),
        )

        return ChatResponse(
            session_id=session_id,
            response=response_text,
            route=result.get("route"),
            reasoning=result.get("reasoning"),
            kb_sources=result.get("kb_sources", []),
            ticket=ticket_data,
            escalation=result.get("escalation"),
            timestamp=timestamp,
        )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process your message: {str(exc)}",
        ) from exc


# --------------------------------------------------
# Conversation history endpoints
# --------------------------------------------------

@app.get("/conversations")
def my_conversations(
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Return all conversations belonging to the current user."""

    conversations = list_conversations(current_user["user_id"])

    return {"conversations": conversations, "total": len(conversations)}


@app.get("/history/{session_id}")
def get_history(
    session_id: str,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Return one conversation belonging to the current user."""

    messages = get_messages(session_id, current_user["user_id"])

    if not messages:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found.",
        )

    return {"session_id": session_id, "messages": messages}


@app.delete("/history/{session_id}")
def remove_history(
    session_id: str,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Delete one of the current user's conversations."""

    deleted = delete_conversation(session_id, current_user["user_id"])

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found.",
        )

    return {"deleted": True}


@app.get("/stats")
def my_stats(
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Summarise how the assistant has handled the user's requests."""

    user_id = current_user["user_id"]
    stats = get_stats(user_id)
    tickets = get_all_tickets(user_id=user_id)

    stats["tickets_total"] = len(tickets)
    stats["tickets_resolved"] = sum(
        1 for t in tickets if t["status"] in ("Resolved", "Closed")
    )

    return stats


# --------------------------------------------------
# User-specific ticket endpoints
# --------------------------------------------------

@app.get("/tickets")
def list_tickets(
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Return only tickets belonging to the current user."""

    tickets = get_all_tickets(
        user_id=current_user["user_id"],
    )

    return {
        "tickets": tickets,
        "total": len(tickets),
    }


@app.get("/tickets/{ticket_id}")
def retrieve_ticket(
    ticket_id: str,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    """Retrieve a ticket only if it belongs to the current user."""

    ticket = get_ticket(
        ticket_id=ticket_id,
        user_id=current_user["user_id"],
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found.",
        )

    return ticket


# --------------------------------------------------
# Application entry point
# --------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )