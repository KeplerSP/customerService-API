from fastapi import FastAPI

from app.routers import (
    tickets,
    categories,
    agents,
    customers,
)

app = FastAPI(
    title="Support Ticket API",
    version="1.0.0"
)

app.include_router(tickets.router, prefix="/api", tags=["Tickets"])
app.include_router(categories.router, prefix="/api/categories", tags=["Categories"])
app.include_router(agents.router, prefix="/api/agents", tags=["Agents"])
app.include_router(customers.router, prefix="/api/customers", tags=["Customers"])
