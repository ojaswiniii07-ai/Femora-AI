"""Script to launch Uvicorn ASGI server for Project Femora Backend on port 8000."""

import sys
import uvicorn

def main():
    print("=" * 70)
    print("         PROJECT FEMORA - STARTING UVICORN BACKEND SERVER")
    print("=" * 70)
    print(" Access API Docs at:  http://127.0.0.1:8000/docs")
    print(" Access ReDoc at:     http://127.0.0.1:8000/redoc")
    print(" Listening on:        http://127.0.0.1:8000")
    print("=" * 70 + "\n")

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

if __name__ == "__main__":
    main()
