# Blog · API independiente

Backend FastAPI, SQLAlchemy y SQLite. Administra el contenido del blog y las
sesiones del panel. Puede ejecutarse sin las carpetas de los frontends.

## Ejecutar

```bash
./iniciar.sh
```

El script crea `.venv` si falta, instala las dependencias de `requirements.lock`,
genera una clave aleatoria en `.env` y carga una sola vez `contenido_personal.json`.
La instalación inicial necesita acceso a los paquetes o una caché local.
Se verificó con Python 3.14.

- API: http://127.0.0.1:8000/api/v1
- Documentación: http://127.0.0.1:8000/docs
- Salud: http://127.0.0.1:8000/health → `{"status":"ok"}`

`/` y `/admin/` no alojan frontends. Abre los sitios en sus propios servidores:
por defecto, blog en el puerto 5500 y panel en el 5501.

## Configuración

Consulta `.env.example`. Puedes copiarlo a `.env` antes del primer arranque:
`ADMIN_KEY` vacío permite que `configurar.py` genere una clave. Nunca subas la
clave real. Para elegir otra:

```bash
.venv/bin/python configurar.py --change-password
```

Reinicia después de cambiarla. Para los frontends separados se permiten por
defecto `http://127.0.0.1:5500`, `http://127.0.0.1:5501` y sus variantes localhost.
Edita `CORS_ORIGINS` cuando cambien. Usa el mismo host en los tres servicios.

`DATABASE_URL` cambia la conexión; por defecto se crea `blog.db` dentro de esta
carpeta. `MEDIA_DIR` cambia la carpeta de archivos subidos. `BLOG_HOST` y `BLOG_PORT`
configuran Uvicorn en el script. Para HTTPS en producción usa
`ENVIRONMENT=production`; el acceso administrativo requiere cookies entre el
mismo sitio o un proxy bajo el origen del panel.

## Datos

`contenido_personal.json` contiene los datos públicos iniciales. La importación
es idempotente y conserva ediciones posteriores. La copia del repositorio no
incluye la base, las sesiones ni los medios subidos de instalaciones anteriores.

Para migrar una instalación existente, detén la API original, respalda su
`blog.db` y `media/` y cópialos a esta carpeta antes del arranque. Si usabas rutas
personalizadas, respeta `DATABASE_URL` y `MEDIA_DIR`. Usa una clave nueva en la
nueva instalación. Los archivos originales `/img/` pertenecen al frontend público.

Respalda base y medios por separado; están excluidos de Git. La exportación JSON
no incluye los binarios y no sustituye ese respaldo.

## Contrato del dominio

Se mantienen los recursos y reglas de la versión 1.1.0:

- Entradas, cursos, aprendizajes, hobbies, fotografías y contactos.
- Sesión por cookie HttpOnly o autorización Bearer.
- Perfil, resumen administrativo y exportación.
- Carga binaria de imágenes en `POST /api/v1/archivos`; consulta en `/media/`.
- Escrituras protegidas; solo entradas publicadas para visitantes.
- Paginación de hasta 50 elementos, cuerpos de hasta 100 KiB y archivos de hasta 10 MiB.

El cambio de organización retira las rutas estáticas de los frontends y los
indicadores `admin` y `sitio` de `/health`. No altera las rutas de `/api/v1`.
El PDF del contrato anterior describe la instalación integrada; esta diferencia
operativa debe tenerse en cuenta al consultarlo.

## Pruebas

```bash
.venv/bin/python -m pytest -q
```

Las pruebas usan SQLite en memoria y archivos temporales. Incluyen el acceso
por cookie desde el origen del panel separado y la operación sin frontends.
