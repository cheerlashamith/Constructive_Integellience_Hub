import os
import sys
import uuid
import threading
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List
from fastapi.staticfiles import StaticFiles

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from backend.config import Config
from backend.llama_service import LlamaService
from backend.prompt_manager import PromptManager
from backend.material_calculator import MaterialCalculator
from backend.cost_calculator import CostCalculator
from backend.guardrails import check_input_guardrails, apply_output_guardrails

app = FastAPI(title="CIH API")

# Setup CORS for the React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Services
config = Config()
llama_service = LlamaService(config)
prompt_manager = PromptManager(config)
material_calculator = MaterialCalculator(config)
cost_calculator = CostCalculator(config)

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]]
    project_context: str

chat_tasks: Dict[str, Any] = {}

@app.post("/api/chat")
def chat_endpoint(request: ChatRequest):
    task_id = str(uuid.uuid4())
    chat_tasks[task_id] = {"status": "generating", "response": ""}
    
    # Layer 2: Input Guardrails
    if not check_input_guardrails(request.message):
        chat_tasks[task_id]["response"] = (
            "Sorry!\n\n"
            "I'm the AI assistant for the Construction Intelligence Hub.\n\n"
            "I can only assist with:\n"
            "• Construction Planning\n"
            "• Material Estimation\n"
            "• Cost Estimation\n"
            "• Building Design\n"
            "• Civil Engineering\n"
            "• Structural Analysis\n"
            "• Construction Safety\n\n"
            "Please ask a construction-related question."
        )
        chat_tasks[task_id]["status"] = "completed"
        return {"task_id": task_id, "status": "generating"}
    
    def generate_chat():
        try:
            sys_prompt = prompt_manager.get_system_prompt()
            messages = [{"role": "system", "content": sys_prompt + "\n\n" + request.project_context}]
            messages.extend(request.history)
            messages.append({"role": "user", "content": request.message})
            
            response = ""
            for token in llama_service.chat(messages):
                response += token
            
            # Layer 3: Output Guardrails
            response = apply_output_guardrails(response)
            
            chat_tasks[task_id]["response"] = response
            chat_tasks[task_id]["status"] = "completed"
        except Exception as e:
            chat_tasks[task_id]["status"] = "error"
            chat_tasks[task_id]["error"] = str(e)
            
    threading.Thread(target=generate_chat).start()
    return {"task_id": task_id, "status": "generating"}

@app.get("/api/chat/status/{task_id}")
def get_chat_status(task_id: str):
    if task_id not in chat_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return chat_tasks[task_id]

class ProjectConfig(BaseModel):
    area: float
    floors: int
    house_type: str

@app.post("/api/calculate")
def calculate_endpoint(config: ProjectConfig):
    try:
        materials = material_calculator.calculate_all(config.area, config.floors, config.house_type)
        costs = cost_calculator.calculate_costs(config.area, config.floors, config.house_type, materials)
        total_cost = cost_calculator.get_total_cost(costs)
        return {
            "materials": materials,
            "costs": costs,
            "total_cost": total_cost
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/weather")
def get_weather(city: str):
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="Weather API key not configured")
    
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={api_key}"
    resp = requests.get(url)
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return resp.json()

@app.post("/api/restart-ollama")
def restart_ollama_endpoint():
    try:
        import subprocess
        import shutil
        import time
        import requests

        # Kill any existing ollama process
        subprocess.run(["taskkill", "/F", "/IM", "ollama.exe"], capture_output=True)
        time.sleep(1.5)  # Allow time for port to clear

        # Find absolute path
        ollama_path = shutil.which("ollama") or r"C:\Users\shami\AppData\Local\Programs\Ollama\ollama.exe"
        
        flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
        subprocess.Popen([ollama_path, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
        
        # Give it a moment to boot up, then test connection
        time.sleep(2.0)
        try:
            requests.get("http://localhost:11434/v1/models", timeout=1)
            return {"status": "success", "message": "Ollama service restarted successfully."}
        except Exception:
            return {"status": "success", "message": "Ollama started, but is still loading models..."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files for the multi-page frontend
public_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
if not os.path.exists(public_path):
    os.makedirs(public_path)
app.mount("/", StaticFiles(directory=public_path, html=True), name="public")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
