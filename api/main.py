"""
FastAPI Main Application
Smart Digital Ledger API for Wholesale Poultry Business
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api.database import init_db
from api import sales, customers, dashboard, payments

# Initialize database
init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events
    """
    # Startup event
    print("🚀 Smart Digital Ledger API is starting...")
    init_db()
    print("✅ Database initialized")
    
    yield
    
    # Shutdown event
    print("🛑 Smart Digital Ledger API is shutting down...")


# Create FastAPI application instance
app = FastAPI(
    title="Smart Digital Ledger API",
    description="API for wholesale poultry business transaction management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware to allow requests from Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ ROUTE REGISTRATION ============

# Include routers
app.include_router(sales.router)
app.include_router(customers.router)
app.include_router(payments.router)
app.include_router(dashboard.router)


# ============ ROOT ENDPOINTS ============

@app.get("/")
def read_root():
    """
    Root endpoint - API information
    """
    return {
        "name": "Smart Digital Ledger API",
        "version": "1.0.0",
        "description": "Wholesale poultry business transaction management system",
        "endpoints": {
            "sales": "/sales",
            "customers": "/customers",
            "dashboard": "/dashboard",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }


@app.get("/health")
def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "message": "API is running"}


# ============ ERROR HANDLERS ============

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """
    Global exception handler
    """
    return {
        "detail": str(exc),
        "status_code": 500
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run the FastAPI application
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
