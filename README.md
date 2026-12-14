# Asistente de documentación con citas

Indexa archivos Markdown con SQLite FTS5 y devuelve un fragmento textual con una cita a su sección. No usa modelos, servicios externos ni dependencias de PyPI.

## Requisitos

- Python 3.11 o posterior con `sqlite3` y FTS5 disponible en la biblioteca SQLite de ese intérprete.
- Git, una terminal y permisos de escritura en la carpeta del proyecto. No necesitás cuentas ni credenciales.
- Para abrir el enlace desde una respuesta guardada, una vista previa de Markdown con soporte para enlaces relativos y anclas de encabezados.

## Instalación

1. Cloná el repositorio y entrá a la carpeta. Los comandos son los mismos en Bash y PowerShell:

```bash
git clone https://github.com/frenchita/python-docs-citation-assistant.git
cd python-docs-citation-assistant
```

2. Comprobá la versión. En Linux o macOS:

```bash
python3 --version
```

   En Windows con PowerShell:

```powershell
py -3 --version
```

No hay paquetes que instalar. Usá los comandos siguientes desde la raíz del proyecto.

## Configuración

- `RAG_DB`: ruta del archivo local del índice. El valor de `.env.example`, `.indice.sqlite3`, es el predeterminado y no requiere cambios. Si elegís otro nombre, una ruta relativa se resuelve desde la raíz del proyecto; también podés elegir una ruta absoluta a una carpeta existente y escribible. El archivo `.env.example` es solo una referencia: el script no lee archivos `.env`.
- Si querés cambiar el valor para la sesión, en Linux o macOS:

```bash
export RAG_DB=mi-indice.sqlite3
```

- En Windows con PowerShell:

```powershell
$env:RAG_DB = 'mi-indice.sqlite3'
```

Usá el mismo valor al indexar y consultar. Si cambiás el nombre, no subas esa base al repositorio.

## Ejecución y verificación

Construí el índice. En Linux o macOS:

```bash
python3 asistente.py indexar
```

En Windows con PowerShell:

```powershell
py -3 asistente.py indexar
```

Salida esperada:

```text
Fragmentos indexados: 3
```

Hacé una pregunta cuya respuesta figure en los documentos y otra sin coincidencia. En Linux o macOS:

```bash
python3 asistente.py preguntar 'Cuál es el plazo de devolución?'
python3 asistente.py preguntar 'Existe una política de reembolso por equipaje?'
```

En Windows con PowerShell:

```powershell
py -3 asistente.py preguntar 'Cuál es el plazo de devolución?'
py -3 asistente.py preguntar 'Existe una política de reembolso por equipaje?'
```

Salida esperada, en ese orden:

```text
El plazo de devolución es de 30 días corridos desde la entrega. El producto debe conservar su embalaje original.

[Fuente: devolucion](docs/politicas.md#devolucion)
No encontré un fragmento que coincida con la pregunta.
```

Para comprobar el enlace desde una vista previa de Markdown, guardá la primera respuesta en `respuesta.md` en la raíz. En Linux o macOS:

```bash
python3 asistente.py preguntar 'Cuál es el plazo de devolución?' > respuesta.md
```

En Windows con PowerShell:

```powershell
py -3 asistente.py preguntar 'Cuál es el plazo de devolución?' | Set-Content -Encoding utf8 respuesta.md
```

Abrí la vista previa de `respuesta.md` y seguí la cita. Debería llevarte a la sección `devolucion` de `docs/politicas.md`. Para probar con tus propios documentos, agregá archivos `.md` UTF-8 directamente en `docs/`, con nombres de archivo simples y secciones de nivel dos. Los encabezados deben ser únicos por archivo, en minúsculas ASCII y con guiones entre palabras. Evitá ejemplos de código con encabezados de nivel dos en esos documentos: el separador no distingue bloques de código. Volvé a indexar después de cada cambio.

## Estructura del proyecto

```text
.
├── .env.example       # Valor de referencia para RAG_DB
├── .gitignore         # Excluye la base predeterminada y las salidas locales
├── README.md          # Instalación, configuración y verificación
├── asistente.py       # Indexación, búsqueda textual y armado de citas
└── docs/
    └── politicas.md   # Tres secciones de ejemplo
```

## Solución de problemas

- `Error: no such module: fts5`: usá una distribución de Python con FTS5 habilitado en su biblioteca SQLite y ejecutá los dos subcomandos con ese intérprete.
- `Error: no existe el índice; ejecutá indexar primero`: corré la indexación antes de consultar y verificá que ambas invocaciones usen el mismo `RAG_DB`.
- `Error: no se encontraron secciones en docs/`: guardá los Markdown directamente en `docs/` y agregá encabezados de nivel dos siguiendo el ejemplo.
- `Error: encabezado inválido o repetido en docs/politicas.md: Devolución`: reemplazá ese encabezado por `devolucion` y no repitas el mismo nombre dentro del archivo.
- `Error: unable to open database file`: verificá que la carpeta padre de `RAG_DB` exista y tengas permisos de escritura, o usá la ruta predeterminada.

## Licencia

Dominio público ([The Unlicense](https://unlicense.org)). Podés usar, copiar, modificar, distribuir y vender este código, para lo que quieras, sin pedir permiso y sin nombrar al autor. Ver [LICENSE](LICENSE).

---

📖 Tutorial completo: https://danielsegovia.com/tutoriales/asistente-fuentes-propias-python/
