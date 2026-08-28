Crea una API Rest con Python usando FastApi y SQLite (sin ORM usando sqlite3 estándar).

Para crear el proyecto y gestionarlo, utiliza poetry y verifica que el entorno virtual se cree correctamente en el directorio de trabajo, no a nivel global.

El nombre de paquete de la app será: com.ismaelcordon.todolist_apirest
El author será: Ismael Cordón Domínguez

La estructura de archivos debe ser limpia y clara, todos los archivos deben nombrarse en inglés y deben estar bajo la ruta /src. La estructura de carpetas debe ser la siguiente:

```
src/
├── main.py
├── models.py
├── schemas.py
├── database.py
├── crud.py
├── api/
│   ├── __init__.py
│   └── todos.py

tests/
│   ├── __init__.py
│   └── test_todos.py
```

La API debe de exponer los siguientes endpoints:

- GET /api/todos → Devuelve todas las tareas. Debe soportar un filtro opcional por estado: ?status=pending o ?status=done
- GET /api/todos/{id} → Devuelve el detalle de una tarea concreta.
- POST /api/todos → Crea una nueva tarea. Recibe un título (obligatorio) y una descripción (opcional).
- PATCH /api/todos/{id} → Actualiza una tarea existente: su título, descripción o estado.
- DELETE /api/todos/{id} → Elimina una tarea.

Todos los parametros deben estar validados con el modelo Pydantic. No aceptes parámetros mal especificados o que no sean del tipo adecuado.

Los errores deben manejarse con HTTPException (por ejemplo: pedir una tarea que no existe debe devolver un 404 claro, no un error críptico del servidor).

Todo el código debe de estar debidamente testeado con pytest y es IMPRESCONDIBLE que corras los tests antes de dar tareas por finalizadas. Debes de usar httpx y el TestClient de FastAPI. Todo test debe de estar en el directorio /tests y debe de ser escrito en inglés. Los tests deben de ser independientes entre sí y no depender del orden de ejecución.

Cuando se acceda a la url del servidor /docs deberá aparecer la documentación automática de la api generado por FASTAPI para poder hacer pruebas de una manera correcta y sencilla.

Crea un README adecuado con lo que hace el proyecto, los endpoints y las reglas descritas con un formato legible y bonito. Escribe los comnados para ejecutar los tests y para levantar el servidor. Y al final del todo pon una línea que sea @Ismael Cordon Domínguez - Claude Code Generated.

Al acabar la implementación sube el código a este repositorio publico: https://github.com/ismaelcordon/claude_code_course en una carpeta que se llame: todolist_apirest.
