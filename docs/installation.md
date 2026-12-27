# Installation

## Windows prerequisites

1. Install Python 3.12.
2. Install Ollama for Windows.
3. Open the project in VS Code.

From the project directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
ollama pull llama3.2:1b
ollama serve
```

In another terminal, activate the environment and run:

```powershell
python -m app.main
```
