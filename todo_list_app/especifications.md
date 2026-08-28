Crea una interfaz web con streamlit para comunicar esta api creada. La interfaz debe de mostrar un panel que debe incluir:

- Una tabla que muestre todas las tareas, con algun indicador visual del estado (por ejemplo, colores diferentes para tareas pendientes y coompletadas)
- Un boto + para crear una nueva tarea con campo de título y descripción.
- Un botón completar junto a cada tareas pendiente, que la cambie a terminada sin pedir confimración.
- Un botón para eliminar junto a cada tarea, que elimine después de pedir confirmación al usuario.
- Un resumen numérico donde se pueda ver cuantas tareas hay en total, cuántas pendeintes y cuántas completadas.

Toda la capa de front end debe de estar en inglés y debe ser clara, sencilla e intuitiva utilizando un estilo minimalista. prioriza botones con iconos en vez de textos cuando sea posible. La interfaz debe de estar en el directorio /src/webapp y debe de ser ejecutable con streamlit.

Para conectarte con la api debes de lanzar el servidor de la api primero para despues poder conectarte con ella desde la web.

Cuando acabes. Mueve todos los archivos a la carpeta todo_list_app borrando así la api_rest y que todo el trabajo cuelgue de todo_list_app/.

Actualiza el README.md con la nueva inforamción acerca de la interfaz web y cómo ejecutarla. Asegúrate de incluir instrucciones claras sobre cómo levantar el servidor de la API y luego ejecutar la aplicación web con Streamlit. Es importante que la api y la web no estén en el mismo puerto para que no haya conflictos. Por ejemplo, la API puede correr en el puerto 8000 y la web en el puerto 8501.

La carpeta principal debe de ser todo_list_app y dentro de ella debe de estar la api_rest y la webapp. La estructura final de carpetas debe ser la siguiente:

```
todo_list_app/
├── api_rest/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── crud.py
│   └── api/
│       ├── __init__.py
│       └── todos.py
├── webapp/
│   ├── main.py
│   ├── client.py (Aquí harás las llamadas a la API usando http usando la librería requests)
│   └── utils.py
tests/
│   ├── __init__.py
│   └── test_todos.py
```

Sube el código al repositorio indicado anteriormente con un nuevo commit que sea chore: add web interface with streamlit for the todo list API.

Elabora un plan y pideme confirmación para cada cosa que vayas a hacer.
