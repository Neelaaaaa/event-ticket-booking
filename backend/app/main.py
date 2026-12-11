from fastapi import FastAPI

app = FastAPI(title="Event Ticket Booking API")


@app.get("/api/health")
def health_check():
    """Simple endpoint to confirm the API is running."""
    return {"status": "ok"}