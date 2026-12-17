# Guion para demostrar y defender la EVA03

**Manuel Soto, Programación Backend**  
**Docente Eric Railef Mansilla**

## Qué mostrar en 5 minutos

1. Abre http://127.0.0.1:8003/ en una ventana privada. Explica que un visitante llega al formulario de login. Intenta una clave incorrecta y luego entra con la cuenta local de demostración.
2. Crea un pedido desde **Nuevo pedido**. Prueba primero un teléfono con letras y después usa +56912345678. Edita el pedido, pasa el estado a **En camino** y úsalo para mostrar el listado web.
3. En Postman de escritorio, abre la colección **EVA03 — Sistema Delivery**. Muestra el GET sin token (401) y solicita el token con **Obtener token**. En el encabezado se envía Authorization con el valor Token y la clave obtenida.
4. Ejecuta **POST crear pedido**, **GET listado**, **GET por ID** y **PUT actualizar estado**. Antes de borrar el ejemplo, recarga la web y muestra el mismo registro en estado **Entregado**. Prueba **DELETE eliminar** y luego **GET eliminado** para obtener 404.
5. Abre la evidencia HTTP/MySQL y muestra las tres verificaciones SQL. Si el docente pide reproducirlas en directo, repite la prueba desde Python con las variables de la cuenta de demostración. Muestra también ambas migraciones de pedidos marcadas como aplicadas.
6. Revoca el token en Postman, muestra el siguiente 401 y cierra la sesión web. Para explicar Git muestra el historial con git log --graph --oneline --all e identifica la base de EVA02, la rama de trabajo y el merge.

## Preguntas probables del profesor

**1. ¿En qué se diferencian el login web y el login de la API?**  
La web usa una sesión de Django identificada por una cookie. Las operaciones web que cambian datos usan POST con protección CSRF. La API valida credenciales en /api/login/, emite un token y lo verifica desde el encabezado de cada petición protegida. Puedo comprobar ambos mecanismos por separado al cerrar una sesión o revocar el token.

**2. ¿Dónde se valida un teléfono o un total incorrecto?**  
Las reglas de ambos campos están en pedidos/models.py. Los formularios ModelForm las aplican en la web y el ModelSerializer las usa en la API. Si envío total 0.50 por Postman, obtengo 400 con el error del campo y la operación se detiene antes de guardar.

**3. ¿Qué recorrido sigue un POST desde Postman hasta MySQL?**  
La URL selecciona la vista Pedidos. Django REST Framework autentica el token, procesa el JSON y valida el cuerpo con PedidoSerializer. Después, save usa el ORM para escribir en la tabla pedidos_pedido. La API devuelve el pedido con su ID y HTTP 201.

**4. ¿Cómo comprobaste que los datos persisten?**  
La prueba HTTP obtiene el ID al crear el pedido. Una conexión SQL independiente lee su cliente, estado y total. La misma prueba confirma el nuevo estado tras PUT y la ausencia de la fila tras DELETE. La web muestra la actualización porque consulta la misma tabla.

**5. ¿Cuál es la diferencia entre makemigrations y migrate?**  
Makemigrations genera archivos de cambios del modelo. Migrate aplica esos cambios a la base real. En esta aplicación, 0001 crea el modelo original y 0002 registra los ajustes de la EVA03. Showmigrations permite comprobar ambas.

**6. ¿Qué diferencia hay entre 400, 401 y 404?**  
400 indica que el cuerpo tiene un error, como un teléfono inválido. 401 indica que falta un token válido o que las credenciales fueron rechazadas. 404 significa que el ID pedido no existe. Se pueden reproducir los tres casos con la colección.

**7. ¿Por qué PUT exige todos los datos editables?**  
PUT representa un reemplazo de esos datos. Si envío solo el estado, obtengo 400 y el registro conserva sus valores. GET y DELETE utilizan el ID para identificar un pedido. POST genera un ID al crear uno nuevo.

**8. ¿Para qué se usa DecimalField?**  
Representa el dinero con precisión decimal. El modelo soporta dos cifras decimales y exige un total mínimo de 1,00. En las pruebas se comprobó que 14.990,50 se guarda como un decimal exacto en MySQL.

**9. ¿Qué pasa cuando revocas el token y cuándo se deja de usar la sesión web?**  
La revocación elimina la clave registrada en la tabla de tokens. Si repito el GET con la misma clave, obtengo 401. En la web, el cierre invalida la sesión de Django y el listado vuelve a pedir autenticación.

**10. ¿Qué evidencia deja el merge y qué parte puedes demostrar?**  
Un merge registra cómo se integran los commits de una rama con la principal. Puedo mostrar el historial, el cambio de EVA02 a EVA03 y recorrer el formulario, el serializer, las vistas y las pruebas. Menciona solo la participación que puedas respaldar con tu trabajo o con commits identificables.
