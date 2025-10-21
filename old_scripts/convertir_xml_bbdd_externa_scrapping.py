import os
import shutil
import pymysql
from lxml import etree
import re

sport_to_game = {
    'BB': '2021_CAL_COL', 'BW': '2021_CAL_COL', 'JS': '2021_CAL_COL', 'MS': '2021_CAL_COL',
    'SA': '2021_CAL_COL', 'TP': '2021_CAL_COL', 'TR': '2021_CAL_COL', 'WS': '2021_CAL_COL',
    'AT': '2019_LIM_PER', 'BD': '2019_LIM_PER', 'BK': '2019_LIM_PER', 'DV': '2019_LIM_PER',
    'FE': '2019_LIM_PER', 'GO': '2019_LIM_PER', 'JU': '2019_LIM_PER', 'SH': '2019_LIM_PER',
    'SQ': '2019_LIM_PER', 'SW': '2019_LIM_PER', 'TE': '2019_LIM_PER', 'TK': '2019_LIM_PER',
    'TT': '2019_LIM_PER', 'WL': '2019_LIM_PER', 'SC': '2019_LIM_PER', 'PP': '2019_LIM_PER',
    'RS': '2019_LIM_PER', 'WW': '2019_LIM_PER', 'AMS': '2015_TOR_CAN', 'APG': '2015_TOR_CAN',
    'APP': '2015_TOR_CAN', 'BMP': '2015_TOR_CAN', 'BO': '2015_TOR_CAN', 'BWR': '2015_TOR_CAN',
    'EIS': '2015_TOR_CAN', 'ESC': '2015_TOR_CAN', 'EXF': '2015_TOR_CAN', 'EXS': '2015_TOR_CAN',
    'JJ': '2015_TOR_CAN', 'KU': '2015_TOR_CAN', 'MY': '2015_TOR_CAN', 'PQ': '2015_TOR_CAN',
    'SB': '2015_TOR_CAN', 'SWS': '2015_TOR_CAN', 'WO': '2015_TOR_CAN', 'BA': '2015_TOR_CAN',
    'BS': '2015_TOR_CAN', 'CH': '2015_TOR_CAN', 'ES': '2015_TOR_CAN', 'KB': '2015_TOR_CAN',
    'ABA': '2015_TOR_CAN', 'PSB': '2015_TOR_CAN', 'ROB': '2015_TOR_CAN', 'TMA': '2015_TOR_CAN',
    'VV': '2015_TOR_CAN', 'WOB': '2015_TOR_CAN', 'BR': '2015_TOR_CAN', 'CT': '2015_TOR_CAN',
    'EQ': '2015_TOR_CAN', 'TW': '2015_TOR_CAN', 'WR': '2015_TOR_CAN', 'AS': '2015_TOR_CAN',
    'BT': '2015_TOR_CAN', 'CC': '2015_TOR_CAN', 'FR': '2015_TOR_CAN', 'FS': '2015_TOR_CAN',
    'SJ': '2015_TOR_CAN', 'SO': '2015_TOR_CAN', 'SS': '2015_TOR_CAN', 'ST': '2015_TOR_CAN',
    'AR': '2015_TOR_CAN', 'BX': '2015_TOR_CAN', 'CB': '2015_TOR_CAN', 'CM': '2015_TOR_CAN',
    'CR': '2015_TOR_CAN', 'GA': '2015_TOR_CAN', 'GR': '2015_TOR_CAN', 'GT': '2015_TOR_CAN',
    'KR': '2015_TOR_CAN', 'MP': '2015_TOR_CAN', 'RO': '2015_TOR_CAN', 'SL': '2015_TOR_CAN',
    'SP': '2015_TOR_CAN', 'WU': '2015_TOR_CAN', 'XQ': '2015_TOR_CAN', 'CF': '2015_TOR_CAN',
    'CS': '2015_TOR_CAN', 'ARC': '2015_TOR_CAN', 'ATH': '2015_TOR_CAN', 'BDM': '2015_TOR_CAN',
    'BMX': '2015_TOR_CAN', 'BOX': '2015_TOR_CAN', 'BWL': '2015_TOR_CAN', 'CLB': '2015_TOR_CAN',
    'CRD': '2015_TOR_CAN', 'CSL': '2015_TOR_CAN', 'CSP': '2015_TOR_CAN', 'CTR': '2015_TOR_CAN',
    'DIV': '2015_TOR_CAN', 'EQU': '2015_TOR_CAN', 'FEN': '2015_TOR_CAN', 'GAR': '2015_TOR_CAN',
    'GLF': '2015_TOR_CAN', 'GRY': '2015_TOR_CAN', 'GTR': '2015_TOR_CAN', 'JES': '2015_TOR_CAN',
    'JJI': '2015_TOR_CAN', 'JUD': '2015_TOR_CAN', 'KTE': '2015_TOR_CAN', 'KUR': '2015_TOR_CAN',
    'MPN': '2015_TOR_CAN', 'MTB': '2015_TOR_CAN', 'PSI': '2015_TOR_CAN', 'ROL': '2015_TOR_CAN',
    'ROW': '2015_TOR_CAN', 'SAL': '2015_TOR_CAN', 'SBO': '2015_TOR_CAN', 'SHO': '2015_TOR_CAN',
    'SKB': '2015_TOR_CAN', 'SQU': '2015_TOR_CAN', 'SWM': '2015_TOR_CAN', 'TEN': '2015_TOR_CAN',
    'TKW': '2015_TOR_CAN', 'TRI': '2015_TOR_CAN', 'TST': '2015_TOR_CAN', 'TTE': '2015_TOR_CAN',
    'WLF': '2015_TOR_CAN', 'WRE': '2015_TOR_CAN', 'WSU': '2015_TOR_CAN', 'BRK': '2015_TOR_CAN',
    'CHS': '2015_TOR_CAN', 'ELS': '2015_TOR_CAN', 'FBL': '2015_TOR_CAN', 'MGO': '2015_TOR_CAN',
    'OWS': '2015_TOR_CAN', 'XQI': '2015_TOR_CAN'
}

def conectar_mysql():
    return pymysql.connect(
        host='138.199.198.74',
        user='bornan-user-dev',
        passwd='12345678',
        db='bornanDev',
        port=3306,
        cursorclass=pymysql.cursors.DictCursor
    )

def crear_carpetas():
    conn = conectar_mysql()
    desconocidos = set()
    with conn.cursor() as cur:
        cur.execute("SELECT DISTINCT SportCode FROM Medals")
        for row in cur.fetchall():
            sport = row['SportCode']
            game_code = sport_to_game.get(sport)
            if not game_code:
                desconocidos.add(sport)
                game_code = "0000_UNK_UNK"
            path = os.path.join(game_code, sport)
            os.makedirs(path, exist_ok=True)
            print(f"📁 Carpeta creada: {path}")
    conn.close()
    if desconocidos:
        print("⚠️ SportCodes desconocidos (añade al diccionario):", ", ".join(sorted(desconocidos)))

def generar_evento():
    conn = conectar_mysql()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM Medals")
        rows = cur.fetchall()

        grouped = {}
        for r in rows:
            sport = r['SportCode']
            game = sport_to_game.get(sport, "0000_UNK_UNK")
            grouped.setdefault((game, sport), []).append(r)

        for (game, sport), items in grouped.items():
            path = os.path.join(game, sport)
            os.makedirs(path, exist_ok=True)

            root = etree.Element("Sport",
                                 GameCode=game,
                                 Code=sport,
                                 SportLN=items[0]['SportLN'],
                                 GenDateTime=items[0]['GenDateTime'] or "189601060000")

            events = {}
            for r in items:
                events.setdefault(r['EventCod'], []).append(r)

            for event_cod, registros in events.items():
                evt = etree.SubElement(root, "Event",
                                       EventCod=event_cod,
                                       Sex=str(registros[0].get('Sex') or ""),
                                       EventDesc=str(registros[0].get('EventDesc') or ""),
                                       StartDate=str(registros[0].get('StartDate') or "").replace("-", ""),
                                       EndDate=str(registros[0].get('EndDate') or "").replace("-", ""),
                                       StatusCod=str(registros[0].get('StatusCod') or ""),
                                       StatusLN=str(registros[0].get('StatusLN') or ""))

                for r in registros:
                    etree.SubElement(evt, "Person",
                                     Register=str(r.get('Register') or ""),
                                     SexCod=str(r.get('SexCod') or ""),
                                     CtryCod=str(r.get('PersonCtryCod') or ""),
                                     CtryLN=str(r.get('PersonCtryLN') or ""),
                                     CtrySN=str(r.get('PersonCtrySN') or ""),
                                     TypeLN=str(r.get('TypeLN') or ""),
                                     LN=str(r.get('LN') or ""),
                                     SN=str(r.get('SN') or ""),
                                     BirthDate=(str(r['BirthDate']).replace("-", "") if r.get('BirthDate') else "19700101"),
                                     HeightCm=str(r.get('HeightCm') or ""),
                                     WeightGr=str(r.get('WeightGr') or ""))

            out = os.path.join(path, f"{sport}EntriesByEvent.xml")
            etree.ElementTree(root).write(out, pretty_print=True, xml_declaration=True, encoding="utf-8")
            print(f"✅ XML evento generado: {out}")
    conn.close()

def generar_medallas():
    conn = conectar_mysql()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM Medals WHERE Ranking IS NOT NULL")
        rows = cur.fetchall()

        grouped = {}
        for r in rows:
            sport = r['SportCode']
            game = sport_to_game.get(sport, "0000_UNK_UNK")
            grouped.setdefault((game, sport), []).append(r)

        for (game, sport), items in grouped.items():
            path = os.path.join(game, sport)
            os.makedirs(path, exist_ok=True)

            root = etree.Element("Sport",
                                 GameCode=game,
                                 Code=sport,
                                 SportLN=items[0]['SportLN'],
                                 GenDateTime=items[0]['GenDateTime'] or "189601060000")

            events = {}
            for r in items:
                events.setdefault(r['EventCod'], []).append(r)

            for event_cod, registros in events.items():
                evt = etree.SubElement(root, "Event",
                                       EventCod=event_cod,
                                       EventDesc=str(registros[0].get('EventDesc') or ""),
                                       StartDate=str(registros[0].get('StartDate') or "").replace("-", ""),
                                       EndDate=str(registros[0].get('EndDate') or "").replace("-", ""),
                                       StatusCod=str(registros[0].get('StatusCod') or ""),
                                       StatusLN=str(registros[0].get('StatusLN') or ""))

                for r in registros:
                    medal = etree.SubElement(evt, "Medal",
                                             Rk=str(r.get('Ranking') or ""),
                                             CtryCod=str(r.get('PersonCtryCod') or ""))
                    etree.SubElement(medal, "Person",
                                     Register=str(r.get('Register') or ""),
                                     SexCod=str(r.get('SexCod') or ""),
                                     CtryCod=str(r.get('PersonCtryCod') or ""),
                                     CtryLN=str(r.get('PersonCtryLN') or ""),
                                     CtrySN=str(r.get('PersonCtrySN') or ""),
                                     TypeLN=str(r.get('TypeLN') or ""),
                                     LN=str(r.get('LN') or ""),
                                     SN=str(r.get('SN') or ""))
            out = os.path.join(path, f"{sport}Medals.xml")
            etree.ElementTree(root).write(out, pretty_print=True, xml_declaration=True, encoding="utf-8")
            print(f"🏅 XML medallas generado: {out}")
    conn.close()

def eliminar_incompletos():
    current_dir = os.getcwd()
    venv_path = os.path.join(current_dir, '.venv')
    for root, dirs, files in os.walk(current_dir, topdown=False):
        if root.startswith(venv_path):
            continue
        if not dirs:
            if not ("EntriesByEvent.xml" in ''.join(files) and "Medals.xml" in ''.join(files)):
                shutil.rmtree(root)
                print(f"🗑️ Carpeta incompleta borrada: {root}")
    print("✅ Carpetas incompletas eliminadas.")

def borrar_todas_las_carpetas():
    current_dir = os.getcwd()
    for item in os.listdir(current_dir):
        path = os.path.join(current_dir, item)
        if os.path.isdir(path) and not item.startswith('.venv'):
            shutil.rmtree(path)
            print(f"🧹 Carpeta eliminada: {item}")
    print("✅ Limpieza total completada (excepto .venv).")

def es_individual(event_desc):
    patrones = [
        "Men's -", "Women's -",
        "Men's Singles", "Women's Singles",
        "Runabout", "Ski", "Techno", "RSX", "Open Laser", "Endurance",
        "Individual", "Trick Skiing", "WakeBoarding",
        "Rings & Pegs", "Lemons & Pegs"
    ]
    if not event_desc:
        return True
    return any(re.search(re.escape(p), event_desc, re.IGNORECASE) for p in patrones)

def generar_rankings():
    conn = conectar_mysql()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM Medals WHERE Ranking IS NOT NULL")
        datos = cursor.fetchall()

    eventos = {}
    for row in datos:
        key = (row['SportCode'], row['EventCod'])
        eventos.setdefault(key, []).append(row)

    for (sport, event_cod), filas in eventos.items():
        game = sport_to_game.get(sport, "0000_UNK_UNK")
        path = os.path.join(game, sport)
        os.makedirs(path, exist_ok=True)

        root = etree.Element("Sport",
            GameCode=game,
            Code=sport,
            SportLN=filas[0].get("SportLN", ""),
            GenDateTime=filas[0].get("GenDateTime", "189601060000")
        )

        evento = etree.SubElement(root, "Event",
            EventCod=str(event_cod),
            Sex=str(filas[0].get("Sex") or ""),
            EventDesc=str(filas[0].get("EventDesc") or ""),
            StartDate=str(filas[0].get("StartDate") or "").replace("-", ""),
            EndDate=str(filas[0].get("EndDate") or "").replace("-", ""),
            StatusCod=str(filas[0].get("StatusCod") or ""),
            StatusLN=str(filas[0].get("StatusLN") or "")
        )

        ranking = etree.SubElement(evento, "Ranking",
            RankI="RK",
            RankLN="Final Standings",
            RankSN="Final Standings"
        )

        individual = es_individual(filas[0].get("EventDesc"))

        for f in filas:
            br = etree.SubElement(ranking, "BestRank",
                Rank=str(f.get("Ranking") or ""),
                RankPosition=str(f.get("Ranking") or "")
            )

            if individual:
                etree.SubElement(br, "Person",
                    Register=str(f.get("Register") or ""),
                    SexCod=str(f.get("SexCod") or ""),
                    CtryCod=str(f.get("PersonCtryCod") or ""),
                    CtryLN=str(f.get("PersonCtryLN") or ""),
                    CtrySN=str(f.get("PersonCtrySN") or ""),
                    TypeLN="Athlete",
                    LN=str(f.get("LN") or f.get("PersonLN") or ""),
                    SN=str(f.get("SN") or f.get("PersonSN") or "")
                )
            else:
                etree.SubElement(br, "Team",
                    Register=str(f.get("Register") or ""),
                    SexCod=str(f.get("SexCod") or ""),
                    CtryCod=str(f.get("PersonCtryCod") or ""),
                    CtryLN=str(f.get("PersonCtryLN") or ""),
                    CtrySN=str(f.get("PersonCtrySN") or ""),
                    TypeLN="Team",
                    LN="", SN=""
                )

        out_path = os.path.join(path, f"{sport}Ranking.xml")
        etree.ElementTree(root).write(out_path, pretty_print=True, encoding="utf-8", xml_declaration=True)
        print(f"📊 XML de ranking generado: {out_path}")

    conn.close()

def generar_entries_by_noc():
    conn = conectar_mysql()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM Medals")
        rows = cur.fetchall()

    grouped = {}
    for r in rows:
        sport = r['SportCode']
        game = sport_to_game.get(sport, "0000_UNK_UNK")
        grouped.setdefault((game, sport), []).append(r)

    for (game, sport), items in grouped.items():
        path = os.path.join(game, sport)
        os.makedirs(path, exist_ok=True)

        root = etree.Element("Sport",
            Code=sport,
            SportLN=items[0].get("SportLN", ""),
            GenDateTime=items[0].get("GenDateTime") or "189601060000"
        )

        for r in items:
            etree.SubElement(root, "Person",
                Register=str(r.get("Register") or ""),
                SexCod=str(r.get("SexCod") or ""),
                CtryCod=str(r.get("PersonCtryCod") or ""),
                CtryLN=str(r.get("PersonCtryLN") or ""),
                CtrySN=str(r.get("PersonCtrySN") or ""),
                TypeLN="Athlete",
                LN=str(r.get("LN") or ""),
                SN=str(r.get("SN") or ""),
                BirthDate=(str(r['BirthDate']).replace("-", "") if r.get('BirthDate') else ""),
                HeightCm=str(r.get("HeightCm") or ""),
                WeightGr=str(r.get("WeightGr") or "")
            )

        out = os.path.join(path, f"{sport}EntriesByNoc.xml")
        etree.ElementTree(root).write(out, pretty_print=True, xml_declaration=True, encoding="utf-8")
        print(f"🧾 XML EntriesByNoc generado: {out}")

    conn.close()



if __name__ == "__main__":
    while True:
        print("\nSeleccione una opción:")
        print("1: Crear carpetas")
        print("2: Generar XML")
        print("3: Eliminar carpetas incompletas")
        print("4: Borrar TODAS las carpetas")
        print("5: Salir")

        opcion = input("Ingrese número de opción: ")

        if opcion == "1":
            crear_carpetas()
        elif opcion == "2":
            generar_evento()
            generar_medallas()
            generar_rankings()
            generar_entries_by_noc()
        elif opcion == "3":
            eliminar_incompletos()
        elif opcion == "4":
            borrar_todas_las_carpetas()
        elif opcion == "5":
            print("Saliendo...")
            break
        else:
            print("Opción inválida.")