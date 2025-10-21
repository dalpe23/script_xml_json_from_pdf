# Script XML/JSON desde BBDD rellenada por PDF con datos OCR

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
# Base de datos MySQL principal
DB_HOST=tu_host_aqui
DB_USER=tu_usuario_aqui
DB_PASSWORD=tu_password_aqui
DB_NAME=tu_base_de_datos_aqui
DB_PORT=3306

# Base de datos MySQL externa (scrapping local)
DB_HOST_EXTERNA=localhost
DB_USER_EXTERNA=tu_usuario_aqui
DB_PASSWORD_EXTERNA=tu_password_aqui
DB_NAME_EXTERNA=scrapping
DB_PORT_EXTERNA=3306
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

### Script de conversión a JSON desde BD Externa (`convertir_json_bbdd_externa.py`)

Genera archivos JSON desde la base de datos de scrapping local (tabla `Medals_202509091134`).

```bash
python convertir_json_bbdd_externa.py
```

**Diferencias con el script principal:**
- ✅ Usa la base de datos externa configurada en `DB_HOST_EXTERNA`
- ✅ Lee de la tabla `Medals_202509091134` (formato antiguo de scrapping)
- ✅ Genera salida en `JSON_OUT_BBDD_EXTERNA/`
- ✅ Usa `SportCode` como código de disciplina
- ✅ Mapea juegos históricos (2015_TOR_CAN, 2019_LIM_PER, 2021_CAL_COL)
- ✅ **NO inventa datos** - campos vacíos cuando no hay información

**Opciones del menú:**
1. **Crear carpetas por disciplina** - Crea carpetas con formato `discipline=SportCode`
2. **Generar JSON** - Genera los mismos 4 tipos de archivos JSON que el script principal
3. **Eliminar carpetas vacías** - Limpia carpetas vacías dentro de `JSON_OUT_BBDD_EXTERNA/`
4. **Borrar contenido de JSON_OUT_BBDD_EXTERNA** - Elimina todo el contenido generado
5. **Salir** - Finaliza el programa

**Campos que usa de la BD externa:**
- `SportCode`, `SportLN` - Código y nombre del deporte
- `EventCod`, `EventDesc`, `Sex` - Información del evento
- `Register`, `Ranking` - Identificador y posición
- `PersonCtryCod`, `PersonCtryLN` - Código y nombre del país
- `LN`, `SN` - Apellido y nombre del atleta
- `BirthDate`, `StatusCod` - Fecha de nacimiento y estado
- `StartDate`, `EndDate` - Fechas del evento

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

### JSON (Base de datos principal)
```
├── JSON_OUT/
│   ├── discipline=ATH/
│   │   ├── ATH_EntriesByEvent_M.100M------------.json
│   │   ├── ATH_MedallistsByEvent_M.100M------------.json
│   │   ├── ATH_FinalRanking_M.100M------------.json
│   │   └── ATH_MedalStandings_ATH.json
```

### JSON (Base de datos externa - scrapping)
```
├── JSON_OUT_BBDD_EXTERNA/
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
- Las carpetas `JSON_OUT/`, `JSON_OUT_BBDD_EXTERNA/` y otros directorios de datos están excluidos de git
- Los archivos SQL y dumps de base de datos (`*.sql`, `*.dump`) también están excluidos
- Asegúrate de tener espacio suficiente en disco antes de generar archivos masivos
- El script de BD externa **no inventa datos** - usa solo información disponible en la base de datos

