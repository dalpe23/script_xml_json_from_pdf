import os
import pymysql
import shutil
from lxml import etree
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env
load_dotenv()

def conectar_mysql():
    try:
        conn = pymysql.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            passwd=os.getenv('DB_PASSWORD'),
            db=os.getenv('DB_NAME'),
            port=int(os.getenv('DB_PORT', 3306)),
            cursorclass=pymysql.cursors.DictCursor
        )
        print("✅ Conexión establecida.")
        return conn
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return None

def crear_carpetas():
    conn = conectar_mysql()
    if not conn:
        return

    with conn.cursor() as cur:
        cur.execute("""
            SELECT DISTINCT
                m.CODGAME,
                m.discipline_cod,
                g.Committee,
                g.Type
            FROM Medals m
            JOIN Games g ON m.CODGAME = g.CODGAME
        """)
        registros = cur.fetchall()
        print(f"📁 Total combinaciones encontradas: {len(registros)}")

        for row in registros:
            codgame    = row['CODGAME']
            disciplina = row['discipline_cod']
            committee  = row['Committee'] or 'UNKNOWN'
            tipo       = row['Type']      

            if not codgame or not disciplina:
                print(f"⚠️  Saltando registro inválido: {row}")
                continue

            codgame_folder = codgame.replace("-", "_")

            if committee == 'CCS':
                base = os.path.join(committee, codgame_folder)
            else:
                base = os.path.join(committee, tipo or 'UNKNOWN', codgame_folder)

            path = os.path.join(base, disciplina)
            os.makedirs(path, exist_ok=True)
            print(f"🗂️  Carpeta creada: {path}")

    conn.close()
    print("✅ Proceso de creación de carpetas finalizado.")

def obtener_nombres_atletas(cursor):
    cursor.execute("SELECT CODATH, name FROM Athletes")
    return {row['CODATH']: row['name'] for row in cursor.fetchall()}

def obtener_comites_tipos(cursor):
    cursor.execute("SELECT CODGAME, Committee, Type FROM Games")
    return {
        row['CODGAME']: (row['Committee'] or 'UNKNOWN', row['Type'])
        for row in cursor.fetchall()
    }

def obtener_disciplinas(cursor):
    cursor.execute("SELECT CODDISC, name FROM Disciplines")
    return {row['CODDISC']: row['name'] for row in cursor.fetchall()}

def obtener_eventos(cursor):
    cursor.execute("SELECT CODEVENT, name FROM Event")
    return {row['CODEVENT']: row['name'] for row in cursor.fetchall()}

def obtener_nocs(cursor):
    cursor.execute("SELECT CODNOC, name FROM NOC")
    return {row['CODNOC']: row['name'] for row in cursor.fetchall()}

def generar_xmls():
    conn = conectar_mysql()
    if not conn:
        return
    with conn.cursor() as cur:
        disciplines_map = obtener_disciplinas(cur)
        events_map      = obtener_eventos(cur)
        names           = obtener_nombres_atletas(cur)
        games_map       = obtener_comites_tipos(cur)

        cur.execute("SELECT CODEVENT, Gender FROM Event")
        gender_map = {row['CODEVENT']: row['Gender'] for row in cur.fetchall()}

        cur.execute("SELECT * FROM Medals")
        rows = cur.fetchall()
        print(f"📦 Generando XML para {len(rows)} registros...")

        grouped = {}
        for m in rows:
            if not m['CODGAME'] or not m['discipline_cod']:
                continue
            grouped.setdefault((m['CODGAME'], m['discipline_cod']), []).append(m)

        for (codgame, disciplina), medals in grouped.items():
            events = {}
            for m in medals:
                events.setdefault(m['event_cod'], []).append(m)
            valid_events = {
                ec: ms for ec, ms in events.items()
                if not any(x['athlete_cod'] is None for x in ms)
            }
            if not valid_events:
                print(f"⚠️ No hay datos para {codgame}/{disciplina}, se omite.")
                continue

            comm, tipo = games_map.get(codgame, ("UNKNOWN","UNKNOWN"))
            carpeta    = codgame.replace("-", "_")
            if comm == "CCS":
                base = os.path.join(comm, carpeta)
            else:
                base = os.path.join(comm, tipo or "UNKNOWN", carpeta)
            path = os.path.join(base, disciplina)

            if not os.path.isdir(path):
                print(f"🚫 Carpeta no existe: {path}")
                continue

            root = etree.Element(
                "Sport",
                GameCode=codgame,
                Code=disciplina,
                SportLN=disciplines_map.get(disciplina, disciplina),
                GenDateTime="189601060000"
            )

            for event_cod, ms in valid_events.items():
                sex_value = gender_map.get(event_cod, "M")
                evt = etree.SubElement(
                    root, "Event",
                    EventCod=event_cod,
                    Sex=sex_value,
                    EventDesc=events_map.get(event_cod, "Unknown Event"),
                    StartDate="18960106",
                    EndDate="18960110",
                    StatusCod="110",
                    StatusLN="Official"
                )

                for m in ms:
                    full_name = names.get(m['athlete_cod'], "Unknown")
                    attrs = {
                        "Register": str(m['id_medal']),
                        "LN": full_name,
                        "SN": full_name
                    }
                    etree.SubElement(evt, "Athlete", **attrs)

            #out = os.path.join(path, f"{disciplina}EntriesByNOC.xml")
            #etree.ElementTree(root).write(
              #  out,
              #  pretty_print=True,
             #   xml_declaration=True,
             #   encoding="utf-8"
           # )
          #  print(f"✅ XML generado: {out}")

    conn.close()

def generar_evento():
    conn = conectar_mysql()
    if not conn:
        return
    with conn.cursor() as cur:
        disciplines_map = obtener_disciplinas(cur)
        events_map      = obtener_eventos(cur)
        nocs_map        = obtener_nocs(cur)
        names           = obtener_nombres_atletas(cur)
        games_map       = obtener_comites_tipos(cur)

        cur.execute("SELECT CODEVENT, Gender FROM Event")
        gender_map = {row['CODEVENT']: row['Gender'] for row in cur.fetchall()}

        cur.execute("SELECT * FROM Medals")
        rows = cur.fetchall()
        print(f"📦 Generando XML para {len(rows)} registros...")

        grouped = {}
        for m in rows:
            if not m['CODGAME'] or not m['discipline_cod']:
                continue
            grouped.setdefault((m['CODGAME'], m['discipline_cod']), []).append(m)

        for (codgame, disciplina), medals in grouped.items():
            events = {}
            for m in medals:
                events.setdefault(m['event_cod'], []).append(m)
            valid_events = {
                ec: ms for ec, ms in events.items()
                if not any(x['athlete_cod'] is None for x in ms)
            }
            if not valid_events:
                print(f"⚠️ No hay datos para {codgame}/{disciplina}, se omite.")
                continue

            comm, tipo = games_map.get(codgame, ("UNKNOWN","UNKNOWN"))
            carpeta    = codgame.replace("-", "_")
            if comm == "CCS":
                base = os.path.join(comm, carpeta)
            else:
                base = os.path.join(comm, tipo or "UNKNOWN", carpeta)
            path = os.path.join(base, disciplina)
            os.makedirs(path, exist_ok=True)

            root = etree.Element(
                "Sport",
                GameCode=codgame,
                Code=disciplina,
                SportLN=disciplines_map.get(disciplina, disciplina),
                GenDateTime="189601060000"
            )

            for event_cod, ms in valid_events.items():
                sex_value = gender_map.get(event_cod, "M")
                evt = etree.SubElement(
                    root, "Event",
                    EventCod=event_cod,
                    Sex=sex_value,
                    EventDesc=events_map.get(event_cod, "Unknown Event"),
                    StartDate="18960106",
                    EndDate="18960110",
                    StatusCod="110",
                    StatusLN="Official"
                )

                for m in ms:
                    noc       = m.get('noc_cod') or ""
                    ctry_name = nocs_map.get(noc, "")
                    full_name = names.get(m['athlete_cod'], "Unknown")
                    sexcod_value = gender_map.get(event_cod, "M")
                    attrs = {
                        "Register": str(m['id_medal']),
                        "SexCod": sexcod_value,
                        "CtryCod": noc,
                        "CtryLN": ctry_name,
                        "CtrySN": ctry_name,
                        "TypeLN": "Athlete",
                        "LN": full_name,
                        "SN": full_name,
                        "BirthDate": "19700601",
                        "HeightCm": "164",
                        "WeightGr": "65000"
                    }
                    etree.SubElement(evt, "Person", **attrs)

            out = os.path.join(path, f"{disciplina}EntriesByEvent.xml")
            etree.ElementTree(root).write(
                out,
                pretty_print=True,
                xml_declaration=True,
                encoding="utf-8"
            )
            print(f"✅ XML generado: {out}")

    conn.close()

def generar_medallas():
    conn = conectar_mysql()
    if not conn:
        return
    with conn.cursor() as cur:
        disciplines_map = obtener_disciplinas(cur)
        events_map      = obtener_eventos(cur)
        nocs_map        = obtener_nocs(cur)
        names           = obtener_nombres_atletas(cur)
        games_map       = obtener_comites_tipos(cur)

        cur.execute("SELECT CODEVENT, Gender FROM Event")
        gender_map = {row['CODEVENT']: row['Gender'] for row in cur.fetchall()}

        cur.execute("SELECT * FROM Medals WHERE medalla IS NOT NULL")
        rows = cur.fetchall()
        print(f"📦 Generando XML para {len(rows)} registros...")

        grouped = {}
        for m in rows:
            if not m['CODGAME'] or not m['discipline_cod']:
                continue
            grouped.setdefault((m['CODGAME'], m['discipline_cod']), []).append(m)

        for (codgame, disciplina), medals in grouped.items():
            events = {}
            for m in medals:
                events.setdefault(m['event_cod'], []).append(m)
            if not events:
                print(f"⚠️ No hay medallas para {codgame}/{disciplina}, se omite.")
                continue

            comm, tipo = games_map.get(codgame, ("UNKNOWN","UNKNOWN"))
            carpeta    = codgame.replace("-", "_")
            if comm == "CCS":
                base = os.path.join(comm, carpeta)
            else:
                base = os.path.join(comm, tipo or "UNKNOWN", carpeta)
            path = os.path.join(base, disciplina)
            if not os.path.isdir(path):
                print(f"🚫 Carpeta no existe: {path}")
                continue

            root = etree.Element(
                "Sport",
                GameCode=codgame,
                Code=disciplina,
                SportLN=disciplines_map.get(disciplina, disciplina),
                GenDateTime="189601060000"
            )

            for event_cod, ms in events.items():
                sex_value = gender_map.get(event_cod, "M")
                evt = etree.SubElement(
                    root, "Event",
                    EventCod=event_cod,
                    Sex=sex_value,
                    EventDesc=events_map.get(event_cod, "Unknown Event"),
                    StartDate="18960106",
                    EndDate="18960110",
                    StatusCod="110",
                    StatusLN="Official"
                )

                for m in ms:
                    noc       = m.get('noc_cod') or ""
                    ctry_name = nocs_map.get(noc, "")
                    full_name = names.get(m['athlete_cod'], "Unknown")
                    medal = etree.SubElement(
                        evt, "Medal",
                        Rk=str(m.get('posicion') or ""),
                        CtryCod=noc
                    )
                    sexcod_value = gender_map.get(event_cod, "M")
                    attrs = {
                        "Register": str(m['id_medal']),
                        "SexCod": sexcod_value,
                        "CtryCod": noc,
                        "CtryLN": ctry_name,
                        "CtrySN": ctry_name,
                        "TypeLN": "Athlete",
                        "LN": full_name,
                        "SN": full_name
                    }
                    etree.SubElement(medal, "Person", **attrs)

            out = os.path.join(path, f"{disciplina}Medals.xml")
            etree.ElementTree(root).write(
                out,
                pretty_print=True,
                xml_declaration=True,
                encoding="utf-8"
            )
            print(f"✅ XML generado: {out}")

    conn.close()

def generar_ranking():
    conn = conectar_mysql()
    if not conn:
        return

    with conn.cursor() as cur:
        disciplines_map = obtener_disciplinas(cur)
        events_map      = obtener_eventos(cur)
        nocs_map        = obtener_nocs(cur)
        names           = obtener_nombres_atletas(cur)
        games_map       = obtener_comites_tipos(cur)

        cur.execute("SELECT CODEVENT, Gender, name AS EventDesc FROM Event")
        gender_map = {}
        event_desc_map = {}
        for row in cur.fetchall():
            gender_map[row['CODEVENT']] = row['Gender']
            event_desc_map[row['CODEVENT']] = row['EventDesc']

        cur.execute("SELECT * FROM Medals WHERE posicion IS NOT NULL")
        rows = cur.fetchall()
        print(f"📦 Generando Ranking.xml para {len(rows)} registros...")

        grouped = {}
        for m in rows:
            if not m['CODGAME'] or not m['discipline_cod']:
                continue
            grouped.setdefault((m['CODGAME'], m['discipline_cod']), []).append(m)

        for (codgame, disciplina), medals in grouped.items():
            events = {}
            for m in medals:
                events.setdefault(m['event_cod'], []).append(m)
            if not events:
                continue

            comm, tipo = games_map.get(codgame, ("UNKNOWN", "UNKNOWN"))
            carpeta    = codgame.replace("-", "_")
            base       = os.path.join(comm, tipo or "UNKNOWN", carpeta) if comm != "CCS" else os.path.join(comm, carpeta)
            path       = os.path.join(base, disciplina)

            if not os.path.isdir(path):
                print(f"🚫 Carpeta no existe: {path}")
                continue

            root = etree.Element(
                "Sport",
                Code=disciplina,
                SportLN="",
                GenDateTime="20231006160714"
            )

            for event_cod, ms in events.items():
                event_desc = event_desc_map.get(event_cod, "Unknown Event")
                sex_value  = gender_map.get(event_cod, "M")

                evt = etree.SubElement(
                    root, "Event",
                    EventCod_LOC="TEAM5-------------",
                    EventCod=event_cod,
                    Sex=sex_value,
                    EventDesc=event_desc,
                    StartDate="",
                    EndDate="",
                    StatusCod="",
                    StatusLN=""
                )

                ranking = etree.SubElement(evt, "Ranking",
                    RankI="RK",
                    RankLN="Final Standings",
                    RankSN="Final Standings"
                )

                for m in sorted(ms, key=lambda x: orden_ranking(x.get("posicion"))):
                    rk  = str(m.get("posicion", ""))
                    res = str(m.get("resultado", ""))
                    noc = m.get("noc_cod") or ""
                    full_name = names.get(m.get("athlete_cod"), "")
                    ctry_name = nocs_map.get(noc, "")

                    es_equipo = 'TEAM' in event_cod.upper() or 'RELAY' in event_desc.upper()

                    best_rank = etree.SubElement(ranking, "BestRank", Rank=rk, RankPosition=rk)

                    if es_equipo:
                        etree.SubElement(best_rank, "Team", {
                            "Register": f"{event_cod}--{noc}1",
                            "SexCod": sex_value,
                            "CtryCod": noc,
                            "CtryLN": ctry_name,
                            "CtrySN": ctry_name,
                            "TypeLN": "Team",
                            "LN": ctry_name,
                            "SN": ctry_name
                        })
                    else:
                        etree.SubElement(best_rank, "Person", {
                            "Register": str(m['id_medal']),
                            "SexCod": sex_value,
                            "CtryCod": noc,
                            "CtryLN": ctry_name,
                            "CtrySN": ctry_name,
                            "TypeLN": "Athlete",
                            "LN": full_name,
                            "SN": full_name,
                            "BirthDate": "19700601",
                        })

            out = os.path.join(path, f"{disciplina}Ranking.xml")
            etree.ElementTree(root).write(
                out,
                pretty_print=True,
                xml_declaration=True,
                encoding="utf-8"
            )
            print(f"✅ Ranking.xml generado: {out}")

    conn.close()

def orden_ranking(val):
    try:
        return int(val)
    except (ValueError, TypeError):
        return 9999  # Para DNF, DNS u otros no numéricos

def borrar_carpetas():
    current_dir = os.getcwd()
    for name in os.listdir(current_dir):
        path = os.path.join(current_dir, name)
        if os.path.isdir(path) and name != '.venv':
            shutil.rmtree(path)
            print(f"🗑️ Carpeta borrada: {path}")
    print("✅ Proceso de borrado de carpetas finalizado.")

def eliminar_incompletos():
    current_dir = os.getcwd()
    venv_path   = os.path.join(current_dir, '.venv')

    for root, dirs, files in os.walk(current_dir, topdown=False):
        if root == venv_path or root.startswith(venv_path + os.sep):
            continue

        if not dirs:
            disciplina = os.path.basename(root)
            evt = f"{disciplina}EntriesByEvent.xml"
            med = f"{disciplina}Medals.xml"
            if not (evt in files and med in files):
                shutil.rmtree(root)
                print(f"🗑️ Carpeta incompleta borrada: {root}")

    for root, dirs, files in os.walk(current_dir, topdown=False):
        if root == venv_path or root.startswith(venv_path + os.sep):
            continue
        for d in dirs:
            dirpath = os.path.join(root, d)
            if dirpath == venv_path or dirpath.startswith(venv_path + os.sep):
                continue
            if os.path.isdir(dirpath) and not os.listdir(dirpath):
                shutil.rmtree(dirpath)
                print(f"🗑️ Carpeta vacía borrada: {dirpath}")

    print("✅ Eliminación de carpetas incompletas y vacías finalizada.")


if __name__ == "__main__":
    while True:
        print("Seleccione una opción:")
        print("1: Generar carpetas")
        print("2: Generar XML")
        print("3: Eliminar incompletos")
        print("4: Borrar TODAS las Carpetas")
        print("5: Salir")

        opcion = input("Ingrese el número de opción: ")

        if opcion == "1":
            crear_carpetas()
        elif opcion == "2":
            generar_xmls()
            generar_evento()
            generar_ranking()
            generar_medallas()
        elif opcion == "3":
            eliminar_incompletos()
        elif opcion == "4":
            borrar_carpetas()
        elif opcion == "5":
            print("Saliendo...")
            break
        else:
            print("Opción no válida.")
