from pathlib import Path
from dotenv import load_dotenv
import os

# 👇 Corrected path (since .env is inside run_app)
env_path = Path(r"C:\chatbot_app\Genai\run_app\.env")

load_dotenv(dotenv_path=env_path)

print("Exists?", env_path.exists())
print("Token:", os.getenv("HUGGINGFACEHUB_API_TOKEN"))
