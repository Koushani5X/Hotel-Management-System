```bash
#!/usr/bin/env bash

cd "$(dirname "$0")" || exit 1

echo "====================================="
echo " Intelligent Hotel Management System"
echo "====================================="
echo

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 is not installed or not available in PATH."
    exit 1
fi

if [ ! -f ".venv/bin/python" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv || {
        echo "Failed to create virtual environment."
        exit 1
    }
fi

echo "Installing required dependencies..."
".venv/bin/python" -m pip install -r requirements.txt || {
    echo "Dependency installation failed."
    exit 1
}

echo
echo "Starting application..."
".venv/bin/python" hotel_app/main.py
