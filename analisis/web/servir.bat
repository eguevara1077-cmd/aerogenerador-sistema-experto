@echo off
REM Sirve la interfaz web en http://localhost:8000 con el asistente IA (Claude).
REM La clave se lee de la variable de entorno ANTHROPIC_API_KEY (o OPENAI_API_KEY,
REM u OLLAMA_MODEL); nunca se expone al navegador. Si no hay ninguna, el chat usa
REM su analizador local simple.
REM Doble clic en este archivo, o ejecutalo desde una terminal. Ctrl+C para parar.
cd /d "%~dp0.."
echo.
echo   Sirviendo la web en  http://localhost:8000
echo   (Ctrl+C para detener)
echo.
start "" http://localhost:8000/index.html
python -m aerogenerador servidor 8000
