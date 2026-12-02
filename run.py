
import subprocess
import sys

processes = []

try:
    print("Starting Hotel Management System...")

    # Start FastAPI Backend
    backend = subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "main:app",
        "--reload",
        "--host", "127.0.0.1",
        "--port", "8000"
    ])

    processes.append(backend)

    # Start Streamlit Frontend
    frontend = subprocess.Popen([
        sys.executable, "-m", "streamlit",
        "run", "frontend.py"
    ])

    processes.append(frontend)

    print("\nBackend: http://127.0.0.1:8000")
    print("API Docs: http://127.0.0.1:8000/docs")
    print("Frontend: http://localhost:8501")
    print("\nBoth applications are running!")
    print("Press CTRL+C to stop both.")

    while True:
        if any(p.poll() is not None for p in processes):
            break

        import time
        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopping applications...")

finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()

    print("Hotel Management System stopped.")
