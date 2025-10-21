# Script XML/JSON desde PDF

Herramienta para generar archivos XML y JSON a partir de datos de una base de datos MySQL.

## Requisitos previos

- Python 3.7 o superior
- MySQL Server (acceso a la base de datos)
- pip (gestor de paquetes de Python)

## Instalación

### 1. Clonar o descargar el proyecto

```bash
git clone <url-del-repositorio>
cd script_xml_json_from_pdf
```

### 2. Crear entorno virtual (recomendado)

```bash
python3 -m venv .venv
```

### 3. Activar el entorno virtual

**En Linux/Mac:**
```bash
source .venv/bin/activate
```

**En Windows:**
```bash
.venv\Scripts\activate
```

### 4. Instalar dependencias

```bash
pip install pymysql lxml python-dotenv
```

### 5. Configurar variables de entorno

Copia el archivo de ejemplo y edítalo con tus credenciales:

```bash
cp .env.example .env
```

Edita el archivo `.env` con tus datos de conexión:

```env
DB_HOST=tu_host_aqui
DB_USER=tu_usuario_aqui
DB_PASSWORD=tu_password_aqui
DB_NAME=tu_base_de_datos_aqui
DB_PORT=3306
```

## Uso

### Script de conversión a XML (`convertir_xml.py`)

Genera archivos XML con información de eventos olímpicos organizados por disciplina.

```bash
python convertir_xml.py
```

**Opciones del menú:**
1. **Generar carpetas** - Crea la estructura de directorios necesaria
2. **Generar XML** - Genera los archivos XML con los datos
   - `EntriesByEvent.xml` - Entradas por evento
   - `Medals.xml` - Medallas por disciplina
   - `Ranking.xml` - Rankings finales
3. **Eliminar incompletos** - Limpia carpetas que no tienen todos los archivos requeridos
4. **Borrar TODAS las Carpetas** - Elimina toda la estructura de carpetas generada
5. **Salir** - Finaliza el programa

### Script de conversión a JSON (`convertir_json.py`)

Genera archivos JSON en formato estructurado para cada disciplina.

```bash
python convertir_json.py
```

**Opciones del menú:**
1. **Crear carpetas por disciplina** - Crea carpetas con formato `discipline=XXX` en `JSON_OUT/`
2. **Generar JSON** - Genera archivos JSON:
   - `EntriesByEvent` - Inscripciones por evento
   - `MedallistsByEvent` - Medallistas por evento
   - `FinalRanking` - Ranking final
   - `MedalStandings` - Tabla de medallas
3. **Eliminar carpetas vacías** - Limpia carpetas vacías dentro de `JSON_OUT/`
4. **Borrar contenido de JSON_OUT** - Elimina todo el contenido generado
5. **Salir** - Finaliza el programa

## Estructura de salida

### XML
```
├── IOC/
│   ├── Summer/
│   │   └── 2024_PAR/
│   │       └── ATH/
│   │           ├── ATHEntriesByEvent.xml
│   │           ├── ATHMedals.xml
│   │           └── ATHRanking.xml
```

### JSON
```
├── JSON_OUT/
│   ├── discipline=ATH/
│   │   ├── ATH_EntriesByEvent_M.100M------------.json
│   │   ├── ATH_MedallistsByEvent_M.100M------------.json
│   │   ├── ATH_FinalRanking_M.100M------------.json
│   │   └── ATH_MedalStandings_ATH.json
```

## Solución de problemas

### Error de conexión a la base de datos

Verifica que:
- Las credenciales en `.env` sean correctas
- El servidor MySQL esté accesible
- El puerto sea el correcto (por defecto 3306)

### Módulo no encontrado

Si recibes errores como `ModuleNotFoundError`, instala las dependencias:

```bash
pip install pymysql lxml python-dotenv
```

### Archivos vacíos o incompletos

1. Ejecuta la opción de eliminar incompletos
2. Vuelve a generar los archivos
3. Verifica que la base de datos tenga los datos necesarios

## Notas importantes

- **No subas el archivo `.env`** al repositorio (ya está en `.gitignore`)
- Las carpetas `JSON_OUT/` y otros directorios de datos están excluidos de git
- Asegúrate de tener espacio suficiente en disco antes de generar archivos masivos

## Licencia

[Especificar licencia aquí]

## Contacto

[Especificar información de contacto aquí]
