# EVA03 de Programación Backend

Sistema Delivery continúa el CRUD de pedidos de la EVA02. La aplicación conserva los datos del pedido, los estados y las pantallas de listado, creación, edición y confirmación de eliminación. La EVA03 integra login web, una API JSON con token y validaciones compartidas. El historial de Git conserva los commits de EVA02.

## Ejecutar desde una copia del código

Requisitos de la demostración verificada. Python 3.12, MySQL Community 8.4 y PowerShell. En el equipo preparado, el acceso directo está en la carpeta EVA03_Demo junto al repositorio.

1. Crea una base MySQL y un usuario local. En el ejemplo, reemplaza el texto de la clave por una propia. El permiso sobre la segunda base permite que Django cree y elimine su base de prueba.
   
   ~~~sql
   CREATE DATABASE pedidos_eva03 CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
   CREATE USER 'eva03'@'localhost' IDENTIFIED BY 'REEMPLAZA_POR_TU_CLAVE';
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES, DROP
     ON pedidos_eva03.* TO 'eva03'@'localhost';
   GRANT ALL PRIVILEGES ON test_pedidos_eva03.* TO 'eva03'@'localhost';
   ~~~

2. Abre PowerShell en la carpeta que contiene manage.py e instala las dependencias en un entorno virtual.

   ~~~powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   $env:DB_NAME = 'pedidos_eva03'
   $env:DB_USER = 'eva03'
   $env:DB_HOST = '127.0.0.1'
   $env:DB_PORT = '3306'   # Usa 3308 en el equipo de demostración.
   $env:DB_PASSWORD = 'REEMPLAZA_POR_TU_CLAVE'
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py createsuperuser
   .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8003
   ~~~

3. Abre http://127.0.0.1:8003/ e inicia sesión. En desarrollo Django genera una clave local ignorada por Git. Las credenciales del equipo de demostración se guardan fuera del repositorio.

## API REST

Envía JSON con Content-Type application/json. Para las rutas de pedidos y la revocación, incluye Authorization con el valor Token seguido por un espacio y la clave devuelta por el login.

| Método | Ruta | Resultado |
|---|---|---|
| POST | /api/login/ | 200 y token con username y password válidos |
| GET | /api/pedidos/ | 200 y arreglo JSON |
| GET | /api/pedidos/{id}/ | 200 y pedido JSON |
| POST | /api/pedidos/ | 201 y pedido creado |
| PUT | /api/pedidos/{id}/ | 200 y pedido actualizado |
| DELETE | /api/pedidos/{id}/ | 204 y respuesta vacía |
| POST | /api/logout/ | 204 y revocación del token |

POST requiere cliente, direccion, telefono, descripcion_productos y total. El estado inicial es Pendiente si se omite; PUT requiere todos los campos editables. El total debe ser al menos 1,00 y admite hasta dos decimales. El teléfono admite entre 8 y 14 dígitos y un signo + inicial opcional. Los estados válidos salen del modelo. Los errores de validación responden 400, las credenciales o tokens rechazados responden 401 y un pedido inexistente responde 404. El tablero de pedidos es compartido por los operadores autenticados.

## Demostración y evidencia

- [Guion de demostración y preguntas de defensa](Defensa_EVA03.md).
- [Colección de Postman](postman/EVA03.postman_collection.json). En la app de escritorio usa Import, abre el JSON y agrega la clave de la cuenta local en Variables. Ejecuta las solicitudes en orden. La colección conserva el token y el ID de la prueba como variables.
- [Prueba HTTP y comprobación directa en MySQL](evidencia/demo-http-mysql.txt), [migraciones aplicadas](evidencia/migraciones.txt) y [pruebas automatizadas](evidencia/pruebas-django.txt).
- Para repetir las pruebas con MySQL, ejecuta python manage.py test. Para probar el servidor activo con una cuenta de demostración, configura EVA03_USERNAME y EVA03_PASSWORD en la consola y ejecuta python scripts/verificar_demo.py con los mismos parámetros de base. El script crea y elimina su propio pedido y revoca el token de esa cuenta de pruebas.

## Control de versiones

La base de la EVA02 corresponde al commit d77f557. La rama codex/eva03-manuel-soto contiene la ampliación y se integra con un commit de merge en main. Los commits de la evaluación anterior conservan sus autores. La participación y la rama de una segunda persona dependen de su aporte en la EVA03.
