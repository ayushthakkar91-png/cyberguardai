import uvicorn
import os
import sys

if __name__ == "__main__":
    # Add the current directory to sys.path to ensure backend package is found
    sys.path.append(os.getcwd())
    
    # Run Uvicorn
    uvicorn.run("backend.services.api_gateway.main:app", host="127.0.0.1", port=8000, reload=True)
