# Chatbot de Tareas para Telegram

Este proyecto es un bot de Telegram para gestionar tareas personales (ToDo). Utiliza `python-telegram-bot`, `aiosqlite` y un archivo SQLite local para almacenar las tareas por chat.

## Estructura del proyecto

- `run.py`: punto de entrada para ejecutar el bot.
- `config.py`: carga las variables de entorno y valida `TOKEN_BOT`.
- `app/main.py`: construye la aplicación de Telegram, registra los comandos y configura la base de datos.
- `app/bot/handlers.py`: controla comandos básicos del bot como `/start`, `/echo` y `/search`.
- `app/todo/controller.py`: lógica del bot para agregar, listar, actualizar, eliminar y renombrar tareas.
- `app/todo/service.py`: reglas de negocio y validaciones del ToDo.
- `app/todo/repository.py`: acceso a la base de datos SQLite con `aiosqlite`.
- `app/todo/models.py`: modelo de datos `Todo`.
- `app/utils/logger.py`: configuración de logging.
- `data/`: carpeta donde se crea la base de datos SQLite.

## Requisitos

- Python 3.11 o superior
- Virtual environment (recomendado)

## Instalación

1. Crear y activar el entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Instalar las dependencias:

```powershell
pip install -r requirements.txt
```

3. Crear el archivo `.env` en la raíz del proyecto con el token del bot:

```env
TOKEN_BOT=tu_token_de_telegram
```

## Uso

Ejecuta el bot con:

```powershell
python run.py
```

Una vez iniciado, abre tu bot en Telegram y usa `/start` para ver el menú.

## Comandos disponibles

- `/start`: inicia la conversación y muestra el menú principal.
- `/echo <texto>`: responde el mismo texto.
- `/search <término>`: muestra el término buscado.
- `/add <título>`: agrega una nueva tarea.
- `/list`: lista las tareas del chat.
- `/toggle <número>`: marca una tarea como completa o pendiente.
- `/delete <número>`: elimina una tarea por su número de lista.
- `/delete_all`: elimina todas las tareas del chat.

## Funcionalidad del menú

El bot también ofrece un menú interactivo con botones para:

- Agregar tarea
- Listar tareas
- Completar/desmarcar tarea
- Eliminar tarea
- Eliminar todas las tareas
- Renombrar tarea

## Base de datos

El proyecto usa SQLite y crea la base de datos en `data/todos.db`. La tabla `todos` almacena:

- `id`
- `chat_id`
- `title`
- `is_completed`
- `created_at`

## Notas

- Asegúrate de que `TOKEN_BOT` esté definido en `.env` antes de ejecutar el bot.
- El archivo `data/todos.db` se crea automáticamente al iniciar el bot.
- El bot usa `python-telegram-bot` versión `22.8`.

## Licencia

Este proyecto no incluye una licencia específica.
