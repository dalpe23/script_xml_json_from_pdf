#!/usr/bin/env python3

import os
import json
import re
import shutil
import pymysql
from collections import defaultdict
from dotenv import load_dotenv

load_dotenv()

# =========================
#  CONEXIÓN A BD EXTERNA
# =========================
def conectar_mysql():
    """Conectar a la base de datos de scrapping local"""
    try:
        conn = pymysql.connect(
            host=os.getenv('DB_HOST_EXTERNA'),
            user=os.getenv('DB_USER_EXTERNA'),
            passwd=os.getenv('DB_PASSWORD_EXTERNA'),
            db=os.getenv('DB_NAME_EXTERNA'),
            port=int(os.getenv('DB_PORT_EXTERNA', 3306)),
            cursorclass=pymysql.cursors.DictCursor,
            charset="utf8mb4"
        )
        print("✅ Conexión establecida a BD de scrapping.")
        return conn
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return None

# =========================
#  MAPEO DE SPORT TO GAME
# =========================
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

# =========================
#  HELPERS
# =========================
OUT_ROOT = "JSON_OUT_BBDD_EXTERNA"

def iso_date(yyyymmdd):
    """Convertir fecha YYYYMMDD a formato ISO"""
    if not yyyymmdd:
        return None
    s = str(yyyymmdd).replace("-", "")
    if len(s) != 8 or not s.isdigit():
        return None
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"

def medal_code_from_rank(r):
    """Convertir ranking numérico a código de medalla"""
    try:
        r = int(r)
    except:
        return "ME_NONE"
    return {1:"ME_GOLD", 2:"ME_SILVER", 3:"ME_BRONZE"}.get(r, "ME_NONE")

def ensure_disc_dir(discipline_code):
    """Asegurar que existe el directorio de la disciplina"""
    path = os.path.join(OUT_ROOT, f"discipline={discipline_code}")
    os.makedirs(path, exist_ok=True)
    return path

def parse_full_name(surname, given_name):
    """Combinar apellido y nombre"""
    if not surname and not given_name:
        return ""
    return f"{surname or ''} {given_name or ''}".strip()

def get_initials(name):
    """Obtener iniciales de un nombre"""
    if not name:
        return ""
    parts = [part[0].upper() for part in name.split() if part]
    if len(parts) == 1:
        return parts[0] + "."
    return ". ".join(parts) + "."

def generate_name_formats(surname, given_name):
    """Generar todos los formatos de nombre necesarios"""
    if not surname and not given_name:
        return {
            "PrintName": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "TVName": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "SCBName": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "IOCName": {"L1": "", "S1": ""}
        }

    surname = surname or ""
    given_name = given_name or ""
    initials = get_initials(given_name)

    # Formato APELLIDO Nombre (apellido en mayúsculas)
    surname_upper = surname.upper()
    print_l1 = f"{surname_upper} {given_name}".strip()
    print_s1 = f"{surname_upper} {initials}".strip() if initials else surname_upper
    tv_l1 = f"{given_name} {surname_upper}".strip() if given_name else surname_upper
    tv_s1 = f"{initials} {surname_upper}".strip() if initials else surname_upper
    scb_l1 = print_l1
    scb_s1 = print_s1

    return {
        "PrintName": {"L1": print_l1, "S1": print_s1, "L2": print_l1, "S2": print_s1},
        "TVName": {"L1": tv_l1, "S1": tv_s1, "L2": tv_l1, "S2": tv_s1},
        "SCBName": {"L1": scb_l1, "S1": scb_s1, "L2": scb_l1, "S2": scb_s1},
        "IOCName": {"L1": print_l1, "S1": print_l1}
    }

# Cache para optimizar limpieza de championship
_championship_cache = {}

def clean_championship(championship):
    """Limpiar Championship para que solo contenga caracteres alfanuméricos"""
    if not championship:
        return "GAME2023"

    if championship in _championship_cache:
        return _championship_cache[championship]

    clean_champ = re.sub(r'[^a-zA-Z0-9]', '', championship)
    result = clean_champ if clean_champ else "GAME2023"
    _championship_cache[championship] = result
    return result

def get_common_fields(championship):
    """Generar campos comunes para todos los JSONs"""
    year = "2023"

    if championship and "-" in championship:
        year_part = championship.split("-")[0]
        if year_part.isdigit():
            year = year_part
    elif championship and championship[:4].isdigit():
        year = championship[:4]

    return {
        "Source": "OVR",
        "FeedFlag": "P",
        "DateTime": f"{year}-01-01T00:00:00.000Z"
    }

def get_medal_info(position):
    """Determinar información de medalla según posición"""
    try:
        pos_int = int(str(position).rstrip('T'))
    except:
        pos_int = 0

    if pos_int == 1:
        return {
            "Medal": "ME_GOLD",
            "MedalDesc": {
                "L1": "Gold",
                "S1": "G",
                "L2": "Oro",
                "S2": "O"
            }
        }
    elif pos_int == 2:
        return {
            "Medal": "ME_SILVER",
            "MedalDesc": {
                "L1": "Silver",
                "S1": "S",
                "L2": "Plata",
                "S2": "P"
            }
        }
    elif pos_int == 3:
        return {
            "Medal": "ME_BRONZE",
            "MedalDesc": {
                "L1": "Bronze",
                "S1": "B",
                "L2": "Bronce",
                "S2": "B"
            }
        }
    else:
        return {
            "Medal": "",
            "MedalDesc": {
                "L1": "",
                "S1": "",
                "L2": "",
                "S2": ""
            }
        }

def ensure_20_chars(code: str) -> str:
    """GARANTIZAR que cualquier código sea exactamente 20 caracteres"""
    if not code:
        return "M.EVENT-------------"

    if len(code) > 20:
        return code[:20]

    if len(code) < 20:
        return code + "-" * (20 - len(code))

    return code

def is_team_event(event_code: str, ev_desc: str) -> bool:
    """Detectar si un evento es de equipo basado en códigos y descripciones"""
    txt = f"{(event_code or '')} {(ev_desc or '')}".upper()
    team_keywords = (
        "TEAM","TEAMS","RELAY","RELAYS","PAIR","PAIRS","DOUBLES","MIXED TEAM","SQUAD",
        "EQUIPO","EQUIPOS","RELEVO","RELEVOS","PAREJA","PAREJAS","TEAM5","MIXED"
    )
    return any(k in txt for k in team_keywords)

def extract_event_info_from_name(event_name: str, event_code: str):
    """Extraer info del evento desde el nombre"""
    if not event_name:
        return {"weight": "", "gender": "M", "category": "", "is_team": False}

    text = event_name.upper()
    gender = "M"
    if any(word in text for word in ["WOMEN", "FEMALE", "W.", "FEMENINO", "DAMAS"]):
        gender = "W"
    elif any(word in text for word in ["MIXED", "MIXTO"]):
        gender = "X"

    weight = ""
    weight_match = re.search(r'(\d+)\s*KG', text)
    if weight_match:
        weight = weight_match.group(1) + "KG"

    category = ""
    if "U21" in text or "UNDER 21" in text:
        category = "U21"
    elif "U18" in text or "UNDER 18" in text:
        category = "U18"
    elif "SENIOR" in text:
        category = "SEN"
    elif "JUNIOR" in text:
        category = "JUN"

    is_team = is_team_event(event_code, event_name)
    return {"weight": weight, "gender": gender, "category": category, "is_team": is_team}

def format_event_code(event_code: str, event_name: str = "") -> str:
    """Formatear código de evento estilo RSC"""
    if not event_code:
        return ensure_20_chars("")

    if len(event_code) > 15 and event_code.count('-') >= 10:
        return ensure_20_chars(event_code)

    info = extract_event_info_from_name(event_name, event_code)

    if info["weight"]:
        result = f"{info['gender']}.{info['weight']}"
        return ensure_20_chars(result)

    if info["is_team"]:
        text = (event_name + " " + event_code).upper()
        if "BASKETBALL" in text or "BASQUET" in text or any(x in text for x in ["BKB", "5V5", "5X5"]):
            result = f"{info['gender']}.TEAM5"
        elif "SOFTBALL" in text or "BASEBALL" in text or any(x in text for x in ["SBL", "BSB", "9V9"]):
            result = f"{info['gender']}.TEAM9"
        elif "VOLLEYBALL" in text or "VOLLEY" in text or any(x in text for x in ["VLB", "6V6"]):
            result = f"{info['gender']}.TEAM6"
        elif "FOOTBALL" in text or "SOCCER" in text or any(x in text for x in ["FTB", "11V11"]):
            result = f"{info['gender']}.TEAM11"
        elif "3" in text or "TRIO" in text:
            result = f"{info['gender']}.TEAM3"
        else:
            result = f"{info['gender']}.TEAM5"
        return ensure_20_chars(result)

    clean_code = event_code
    discipline_prefixes = ["SJJ", "ATH", "SBL", "CHS", "VLB", "FTB", "BKB", "BSB", "WLF", "BOX"]
    for prefix in discipline_prefixes:
        if clean_code.startswith(prefix):
            clean_code = clean_code[len(prefix):]
            break

    if len(clean_code) > 1 and clean_code[0] in ['M', 'W', 'X']:
        clean_code = clean_code[1:]

    final_code = f"{info['gender']}.{clean_code}"
    return ensure_20_chars(final_code)

# =========================
#  CREAR CARPETAS
# =========================
def crear_carpetas():
    """Crear carpetas por disciplina (SportCode)"""
    conn = conectar_mysql()
    if not conn:
        return

    with conn.cursor() as cur:
        cur.execute("""
            SELECT DISTINCT SportCode
            FROM Medals_202509091134
            WHERE SportCode IS NOT NULL AND SportCode <> ''
        """)
        rows = cur.fetchall()
        os.makedirs(OUT_ROOT, exist_ok=True)
        for r in rows:
            sport_code = r['SportCode']
            path = ensure_disc_dir(sport_code)
            print(f"🗂️  Carpeta creada: {path}")

    conn.close()
    print("✅ Proceso de creación de carpetas finalizado.")

# =========================
#  CONSTRUCCIÓN DE JSON
# =========================
def json_entries_by_event(game_code, discipline, event_code, ev_desc, sex, rows, team_flag):
    """Generar JSON EntriesByEvent"""
    org_to_competitors = defaultdict(list)

    # Deduplicar registros: usar solo el primer registro de cada (Register, PersonCtryCod)
    seen = set()
    unique_rows = []
    for m in rows:
        key = (m.get('Register'), m.get('PersonCtryCod'))
        if key not in seen:
            seen.add(key)
            unique_rows.append(m)

    rows = unique_rows

    for m in rows:
        noc = (m.get('PersonCtryCod') or "").strip()
        ctry_name = m.get('PersonCtryLN') or noc
        surname = m.get('LN') or ""
        given_name = m.get('SN') or ""
        name_formats = generate_name_formats(surname, given_name)

        # Preparar Extensions con datos adicionales de la BD
        extensions = []
        if m.get('HeightCm'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "Height",
                "Pos": 0,
                "Value": str(m.get('HeightCm'))
            })
        if m.get('WeightGr'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "Weight",
                "Pos": 0,
                "Value": str(m.get('WeightGr'))
            })
        if m.get('PersonCtrySN'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "CountryShortName",
                "Pos": 0,
                "Value": str(m.get('PersonCtrySN'))
            })
        if m.get('TypeLN'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "ParticipantType",
                "Pos": 0,
                "Value": str(m.get('TypeLN'))
            })
        if m.get('StatusLN'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "StatusDescription",
                "Pos": 0,
                "Value": str(m.get('StatusLN'))
            })

        comp = {
            "Reg": str(m.get('Register') or ""),
            "Bib": "",
            "Org": noc,
            "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
            "Gender": sex or "M",
            "Category": "",
            "PrintName": name_formats["PrintName"],
            "TVName": name_formats["TVName"],
            "SCBName": name_formats["SCBName"],
            "Function": "",
            "FuncDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "BirthDate": iso_date(m.get('BirthDate')) or "",
            "Seed": "",
            "Status": str(m.get('StatusCod') or ""),
            "Rk": str(m.get('Ranking') or ""),
            "RkEq": str(m.get('Ranking') or "").endswith('T'),
            "RkPo": int(m.get('Ranking')) if str(m.get('Ranking', '')).isdigit() else 0,
            "WLT": "",
            "Result": "",
            "ResDetail": "",
            "IRM": "",
            "Qualified": "",
            "RecordInd": "",
            "Members": [],
            "Extensions": extensions
        }
        org_to_competitors[noc].append(comp)

    organisations = []
    for noc, comps in sorted(org_to_competitors.items()):
        if comps:
            ctry_name = comps[0]["OrgDesc"]["L1"]
            org_desc = {"L1": ctry_name, "S1": "", "L2": ctry_name, "S2": ""}
            organisations.append({"Org": noc, "OrgDesc": org_desc, "Competitors": comps})

    # Preparar Extensions a nivel de evento
    event_extensions = []
    if rows and rows[0].get('StartDate'):
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "StartDate",
            "Pos": 0,
            "Value": iso_date(rows[0].get('StartDate')) or ""
        })
    if rows and rows[0].get('EndDate'):
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "EndDate",
            "Pos": 0,
            "Value": iso_date(rows[0].get('EndDate')) or ""
        })
    if team_flag:
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "IsTeamEvent",
            "Pos": 0,
            "Value": "Y"
        })

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "EntriesByEvent"
    }

    common_fields = get_common_fields(game_code)
    result.update(common_fields)

    result.update({
        "Parameter": event_code,
        "EvDesc": {"L1": ev_desc, "S1": ev_desc, "AL1": ev_desc, "L2": ev_desc, "S2": ev_desc, "AL2": ev_desc},
        "Team": bool(team_flag),
        "Type": "",
        "Category": "",
        "CategoryDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
        "Paralympic": False,
        "ChildEvents": "",
        "MedClass": "",
        "Extensions": event_extensions,
        "Organisations": organisations
    })

    return result

def json_medallists_by_event(game_code, discipline, event_code, ev_desc, sex, rows, team_flag=False):
    """Generar JSON MedallistsByEvent"""
    # Deduplicar registros: usar solo el primer registro de cada (Register, PersonCtryCod)
    seen = set()
    unique_rows = []
    for m in rows:
        key = (m.get('Register'), m.get('PersonCtryCod'))
        if key not in seen:
            seen.add(key)
            unique_rows.append(m)

    rows = unique_rows
    comps = []

    if team_flag:
        # Agrupar por NOC
        noc_groups = defaultdict(list)
        for m in rows:
            medal_rank = m.get('Ranking')
            try:
                mr_int = int(medal_rank)
            except (TypeError, ValueError):
                continue
            if mr_int not in (1, 2, 3):
                continue
            noc = (m.get('PersonCtryCod') or "").strip()
            noc_groups[noc].append(m)

        for noc, noc_rows in noc_groups.items():
            first_row = noc_rows[0]
            medal_rank = first_row.get('Ranking')
            mr_int = int(medal_rank)
            mcode = medal_code_from_rank(mr_int)
            ctry_name = first_row.get('PersonCtryLN') or noc

            members = []
            for m in noc_rows:
                surname = m.get('LN') or ""
                given_name = m.get('SN') or ""
                if surname or given_name:
                    name_formats = generate_name_formats(surname, given_name)
                    member = {
                        "Reg": str(m.get('Register') or ""),
                        "Bib": "",
                        "Org": noc,
                        "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                        "Gender": sex or "M",
                        "Category": "",
                        "PrintName": name_formats["PrintName"],
                        "TVName": name_formats["TVName"],
                        "SCBName": name_formats["SCBName"],
                        "Function": "",
                        "FuncDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
                        "Position": "",
                        "PosDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
                        "Captain": False,
                        "Substitute": False
                    }
                    members.append(member)

            team_comp = {
                "Date": iso_date(first_row.get('EndDate')) or "",
                "Medal": mcode,
                "MedalDesc": {
                    "L1": {"ME_GOLD":"Gold","ME_SILVER":"Silver","ME_BRONZE":"Bronze"}.get(mcode,""),
                    "S1": {"ME_GOLD":"G","ME_SILVER":"S","ME_BRONZE":"B"}.get(mcode,""),
                    "L2": {"ME_GOLD":"Oro","ME_SILVER":"Plata","ME_BRONZE":"Bronce"}.get(mcode,""),
                    "S2": {"ME_GOLD":"O","ME_SILVER":"P","ME_BRONZE":"B"}.get(mcode,"")
                },
                "Phase": "",
                "Order": mr_int,
                "Unit": "",
                "Reg": str(first_row.get('Register') or ""),
                "Bib": "",
                "Org": noc,
                "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "Gender": sex or "M",
                "Category": "",
                "PrintName": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "TVName": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "SCBName": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "Members": members,
                "TeamOfficials": []
            }
            comps.append(team_comp)
    else:
        # Eventos individuales
        for m in rows:
            medal_rank = m.get('Ranking')
            try:
                mr_int = int(medal_rank)
            except (TypeError, ValueError):
                continue
            if mr_int not in (1, 2, 3):
                continue

            mcode = medal_code_from_rank(mr_int)
            noc = (m.get('PersonCtryCod') or "").strip()
            ctry_name = m.get('PersonCtryLN') or noc
            surname = m.get('LN') or ""
            given_name = m.get('SN') or ""
            name_formats = generate_name_formats(surname, given_name)

            # Preparar Extensions con datos adicionales
            extensions = []
            if m.get('HeightCm'):
                extensions.append({
                    "Type": "COMPETITOR_INFO",
                    "Code": "Height",
                    "Pos": 0,
                    "Value": str(m.get('HeightCm'))
                })
            if m.get('WeightGr'):
                extensions.append({
                    "Type": "COMPETITOR_INFO",
                    "Code": "Weight",
                    "Pos": 0,
                    "Value": str(m.get('WeightGr'))
                })
            if m.get('PersonCtrySN'):
                extensions.append({
                    "Type": "COMPETITOR_INFO",
                    "Code": "CountryShortName",
                    "Pos": 0,
                    "Value": str(m.get('PersonCtrySN'))
                })

            comp = {
                "Date": iso_date(m.get('EndDate')) or "",
                "Medal": mcode,
                "MedalDesc": {
                    "L1": {"ME_GOLD":"Gold","ME_SILVER":"Silver","ME_BRONZE":"Bronze"}.get(mcode,""),
                    "S1": {"ME_GOLD":"G","ME_SILVER":"S","ME_BRONZE":"B"}.get(mcode,""),
                    "L2": {"ME_GOLD":"Oro","ME_SILVER":"Plata","ME_BRONZE":"Bronce"}.get(mcode,""),
                    "S2": {"ME_GOLD":"O","ME_SILVER":"P","ME_BRONZE":"B"}.get(mcode,"")
                },
                "Phase": "",
                "Order": mr_int,
                "Unit": "",
                "Reg": str(m.get('Register') or ""),
                "Bib": "",
                "Org": noc,
                "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "Gender": sex or "M",
                "Category": "",
                "PrintName": name_formats["PrintName"],
                "TVName": name_formats["TVName"],
                "SCBName": name_formats["SCBName"],
                "Members": [],
                "TeamOfficials": [],
                "Extensions": extensions
            }
            comps.append(comp)

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "MedallistsByEvent"
    }

    common_fields = get_common_fields(game_code)
    result.update(common_fields)

    # Preparar Extensions a nivel de evento
    event_extensions = []
    if rows and rows[0].get('StartDate'):
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "StartDate",
            "Pos": 0,
            "Value": iso_date(rows[0].get('StartDate')) or ""
        })
    if rows and rows[0].get('EndDate'):
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "EndDate",
            "Pos": 0,
            "Value": iso_date(rows[0].get('EndDate')) or ""
        })
    if team_flag:
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "IsTeamEvent",
            "Pos": 0,
            "Value": "Y"
        })

    result.update({
        "Parameter": event_code,
        "EvDesc": {"L1": ev_desc, "S1": ev_desc, "AL1": ev_desc, "L2": ev_desc, "S2": ev_desc, "AL2": ev_desc},
        "Category": "",
        "CategoryDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
        "ByPhase": False,
        "Phases": [],
        "Extensions": event_extensions,
        "Competitors": comps
    })

    return result

def json_final_ranking(game_code, discipline, event_code, ev_desc, sex, rows, team_flag):
    """Generar JSON FinalRanking"""
    # Deduplicar registros: usar solo el primer registro de cada (Register, PersonCtryCod)
    seen = set()
    unique_rows = []
    for m in rows:
        key = (m.get('Register'), m.get('PersonCtryCod'))
        if key not in seen:
            seen.add(key)
            unique_rows.append(m)

    rows = unique_rows
    comps = []

    for m in rows:
        rk = m.get('Ranking')
        if not rk:
            continue

        noc = (m.get('PersonCtryCod') or "").strip()
        ctry_name = m.get('PersonCtryLN') or noc
        surname = m.get('LN') or ""
        given_name = m.get('SN') or ""
        name_formats = generate_name_formats(surname, given_name)
        medal_info = get_medal_info(rk)

        # Preparar Extensions con datos adicionales
        extensions = []
        if m.get('HeightCm'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "Height",
                "Pos": 0,
                "Value": str(m.get('HeightCm'))
            })
        if m.get('WeightGr'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "Weight",
                "Pos": 0,
                "Value": str(m.get('WeightGr'))
            })
        if m.get('PersonCtrySN'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "CountryShortName",
                "Pos": 0,
                "Value": str(m.get('PersonCtrySN'))
            })
        if m.get('TypeLN'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "ParticipantType",
                "Pos": 0,
                "Value": str(m.get('TypeLN'))
            })
        if m.get('StatusLN'):
            extensions.append({
                "Type": "COMPETITOR_INFO",
                "Code": "StatusDescription",
                "Pos": 0,
                "Value": str(m.get('StatusLN'))
            })

        comp = {
            "Reg": str(m.get('Register') or ""),
            "Bib": "",
            "Org": noc,
            "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
            "Gender": sex or "M",
            "Category": "",
            "PrintName": name_formats["PrintName"],
            "TVName": name_formats["TVName"],
            "SCBName": name_formats["PrintName"],
            "Rk": str(rk),
            "RkEq": str(rk).endswith('T'),
            "RkPo": int(rk) if str(rk).isdigit() else 0,
            "Result": "",
            "Diff": "",
            "TypeRes": "",
            "IRM": "",
            "Seeding": "",
            "Medal": medal_info["Medal"],
            "MedalDesc": medal_info["MedalDesc"],
            "Played": "",
            "Won": "",
            "Lost": "",
            "Tied": "",
            "For": "",
            "Against": "",
            "Average": "",
            "WinRatio": "",
            "PtsFor": "",
            "PtsAgainst": "",
            "PtsAverage": "",
            "Extensions": extensions,
            "Stats": {},
            "Members": [],
            "TeamOfficials": []
        }
        comps.append(comp)

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "FinalRanking"
    }

    common_fields = get_common_fields(game_code)
    result.update(common_fields)

    # Preparar Extensions a nivel de evento
    event_extensions = []
    if rows and rows[0].get('StartDate'):
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "StartDate",
            "Pos": 0,
            "Value": iso_date(rows[0].get('StartDate')) or ""
        })
    if rows and rows[0].get('EndDate'):
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "EndDate",
            "Pos": 0,
            "Value": iso_date(rows[0].get('EndDate')) or ""
        })
    if team_flag:
        event_extensions.append({
            "Type": "EVENT_INFO",
            "Code": "IsTeamEvent",
            "Pos": 0,
            "Value": "Y"
        })

    result.update({
        "Parameter": event_code,
        "EvKey": event_code,
        "EvDesc": {"L1": ev_desc, "S1": ev_desc, "L2": ev_desc, "S2": ev_desc},
        "Category": "",
        "CategoryDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
        "Team": bool(team_flag),
        "PhaseStats": [],
        "Extensions": event_extensions,
        "Competitors": comps
    })

    return result

def json_medal_standings(game_code, discipline, rows):
    """Generar JSON MedalStandings"""
    tally = {}

    for m in rows:
        noc = m.get('PersonCtryCod', '').strip()
        mr = m.get('Ranking')
        sex = m.get('Sex', 'M')

        if not (noc and mr):
            continue

        try:
            mr_int = int(mr)
        except (TypeError, ValueError):
            continue

        if mr_int not in (1, 2, 3):
            continue

        if noc not in tally:
            tally[noc] = {
                "GoldMen": 0, "SilverMen": 0, "BronzeMen": 0, "TotalMen": 0,
                "GoldWomen": 0, "SilverWomen": 0, "BronzeWomen": 0, "TotalWomen": 0,
                "GoldMixed": 0, "SilverMixed": 0, "BronzeMixed": 0, "TotalMixed": 0,
                "ctry_name": m.get('PersonCtryLN') or noc
            }

        gender = sex or "M"
        suffix = "Men" if gender == "M" else ("Women" if gender == "W" else "Mixed")
        counts = tally[noc]

        if mr_int == 1:
            counts[f"Gold{suffix}"] += 1
        elif mr_int == 2:
            counts[f"Silver{suffix}"] += 1
        else:
            counts[f"Bronze{suffix}"] += 1
        counts[f"Total{suffix}"] += 1

    totals = {
        "GoldMen": 0, "SilverMen": 0, "BronzeMen": 0, "TotalMen": 0,
        "GoldWomen": 0, "SilverWomen": 0, "BronzeWomen": 0, "TotalWomen": 0,
        "GoldMixed": 0, "SilverMixed": 0, "BronzeMixed": 0, "TotalMixed": 0,
        "TotalGold": 0, "TotalSilver": 0, "TotalBronze": 0, "TotalTotal": 0
    }

    organisations = []
    for noc, counts in tally.items():
        total_gold = counts["GoldMen"] + counts["GoldWomen"] + counts["GoldMixed"]
        total_silver = counts["SilverMen"] + counts["SilverWomen"] + counts["SilverMixed"]
        total_bronze = counts["BronzeMen"] + counts["BronzeWomen"] + counts["BronzeMixed"]
        total_total = total_gold + total_silver + total_bronze

        ctry_name = counts["ctry_name"]
        org = {
            "Org": noc,
            "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
            "GoldMen": counts["GoldMen"],
            "SilverMen": counts["SilverMen"],
            "BronzeMen": counts["BronzeMen"],
            "TotalMen": counts["TotalMen"],
            "GoldWomen": counts["GoldWomen"],
            "SilverWomen": counts["SilverWomen"],
            "BronzeWomen": counts["BronzeWomen"],
            "TotalWomen": counts["TotalWomen"],
            "GoldMixed": counts["GoldMixed"],
            "SilverMixed": counts["SilverMixed"],
            "BronzeMixed": counts["BronzeMixed"],
            "TotalMixed": counts["TotalMixed"],
            "TotalGold": total_gold,
            "TotalSilver": total_silver,
            "TotalBronze": total_bronze,
            "TotalTotal": total_total
        }
        organisations.append(org)

        totals["GoldMen"] += counts["GoldMen"]
        totals["SilverMen"] += counts["SilverMen"]
        totals["BronzeMen"] += counts["BronzeMen"]
        totals["TotalMen"] += counts["TotalMen"]
        totals["GoldWomen"] += counts["GoldWomen"]
        totals["SilverWomen"] += counts["SilverWomen"]
        totals["BronzeWomen"] += counts["BronzeWomen"]
        totals["TotalWomen"] += counts["TotalWomen"]
        totals["GoldMixed"] += counts["GoldMixed"]
        totals["SilverMixed"] += counts["SilverMixed"]
        totals["BronzeMixed"] += counts["BronzeMixed"]
        totals["TotalMixed"] += counts["TotalMixed"]

    totals["TotalGold"] = totals["GoldMen"] + totals["GoldWomen"] + totals["GoldMixed"]
    totals["TotalSilver"] = totals["SilverMen"] + totals["SilverWomen"] + totals["SilverMixed"]
    totals["TotalBronze"] = totals["BronzeMen"] + totals["BronzeWomen"] + totals["BronzeMixed"]
    totals["TotalTotal"] = totals["TotalGold"] + totals["TotalSilver"] + totals["TotalBronze"]

    organisations.sort(key=lambda x: (-x["TotalGold"], -x["TotalSilver"], -x["TotalBronze"], -x["TotalTotal"], x["Org"]))

    for i, org in enumerate(organisations, 1):
        org["Rk"] = str(i)
        org["RkPo"] = i
        org["RkByTotal"] = str(i)
        org["RkPoByTotal"] = i

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "MedalStandings"
    }

    common_fields = get_common_fields(game_code)
    result.update(common_fields)

    result.update({
        "Parameter": discipline,
        "Totals": totals,
        "Organisations": organisations
    })

    return result

# =========================
#  EXPORTADOR PRINCIPAL
# =========================
def exportar_json():
    """Exportar todos los JSON desde la BD de scrapping"""
    conn = conectar_mysql()
    if not conn:
        return

    with conn.cursor() as cur:
        cur.execute("SELECT * FROM Medals_202509091134")
        rows = cur.fetchall()
        print(f"📦 Preparando JSON para {len(rows)} registros...")

        # Agrupar por (SportCode, EventCod)
        grp = defaultdict(lambda: defaultdict(list))
        by_sport = defaultdict(list)

        for m in rows:
            sport = m.get('SportCode')
            evt = m.get('EventCod')
            if not sport or not evt:
                continue

            game_code = sport_to_game.get(sport, "0000_UNK_UNK")
            grp[sport][evt].append(m)
            by_sport[sport].append(m)

        os.makedirs(OUT_ROOT, exist_ok=True)
        print(f"🗂️ Procesando {len(grp)} disciplinas (SportCode)...")

        for sport, events in grp.items():
            print(f"🏃 Procesando {sport}...")
            disc_dir = ensure_disc_dir(sport)
            game_code = sport_to_game.get(sport, "0000_UNK_UNK")

            # MedalStandings una vez por disciplina
            standings_obj = json_medal_standings(game_code, sport, by_sport[sport])
            with open(os.path.join(disc_dir, f"{sport}_MedalStandings_{sport}.json"), "w", encoding="utf-8-sig") as f:
                json.dump(standings_obj, f, ensure_ascii=False, indent=4)

            # Procesar eventos
            event_count = len(events)
            for idx, (event_code, ev_rows) in enumerate(events.items(), 1):
                if idx % 10 == 0 or idx == event_count:
                    print(f"  📋 Procesando evento {idx}/{event_count}: {event_code}")

                if not ev_rows:
                    continue

                # Obtener valores comunes del primer registro
                first = ev_rows[0]
                sex = first.get('Sex', 'M')
                ev_desc = first.get('EventDesc', event_code)
                formatted_event_code = format_event_code(event_code, ev_desc)
                team_flag = is_team_event(event_code, ev_desc)

                # Generar JSONs
                entries_obj = json_entries_by_event(
                    game_code, sport, formatted_event_code, ev_desc, sex, ev_rows, team_flag
                )

                medals_obj = json_medallists_by_event(
                    game_code, sport, formatted_event_code, ev_desc, sex, ev_rows, team_flag
                )

                ranking_obj = json_final_ranking(
                    game_code, sport, formatted_event_code, ev_desc, sex, ev_rows, team_flag
                )

                # Escribir archivos
                with open(os.path.join(disc_dir, f"{sport}_EntriesByEvent_{formatted_event_code}.json"), "w", encoding="utf-8-sig") as f:
                    json.dump(entries_obj, f, ensure_ascii=False, indent=4)

                with open(os.path.join(disc_dir, f"{sport}_MedallistsByEvent_{formatted_event_code}.json"), "w", encoding="utf-8-sig") as f:
                    json.dump(medals_obj, f, ensure_ascii=False, indent=4)

                with open(os.path.join(disc_dir, f"{sport}_FinalRanking_{formatted_event_code}.json"), "w", encoding="utf-8-sig") as f:
                    json.dump(ranking_obj, f, ensure_ascii=False, indent=4)

            print(f"✅ {sport} completado ({event_count} eventos).")

    conn.close()
    print("✅ Exportación JSON finalizada.")

# =========================
#  LIMPIEZA
# =========================
def borrar_carpetas():
    """Borrar todo el contenido de JSON_OUT_BBDD_EXTERNA"""
    json_out_dir = os.path.join(os.getcwd(), OUT_ROOT)
    if not os.path.exists(json_out_dir):
        print("⚠️ La carpeta JSON_OUT_BBDD_EXTERNA no existe.")
        return
    if not os.path.isdir(json_out_dir):
        print("⚠️ JSON_OUT_BBDD_EXTERNA no es una carpeta válida.")
        return

    for name in os.listdir(json_out_dir):
        path = os.path.join(json_out_dir, name)
        if os.path.isdir(path):
            shutil.rmtree(path)
            print(f"🗑️ Carpeta borrada: {path}")
        elif os.path.isfile(path):
            os.remove(path)
            print(f"🗑️ Archivo borrado: {path}")

    print("✅ Proceso de borrado finalizado.")

def eliminar_incompletos():
    """Eliminar carpetas vacías"""
    base = os.path.join(os.getcwd(), OUT_ROOT)
    if not os.path.isdir(base):
        print("⚠️ No existe JSON_OUT_BBDD_EXTERNA todavía.")
        return

    for root, dirs, files in os.walk(base, topdown=False):
        if not files and not dirs:
            shutil.rmtree(root)
            print(f"🗑️ Carpeta vacía borrada: {root}")

    print("✅ Limpieza de vacíos finalizada.")

# =========================
#  MENÚ
# =========================
if __name__ == "__main__":
    while True:
        print("\nSeleccione una opción:")
        print("1: Crear carpetas por disciplina (SportCode)")
        print("2: Generar JSON (EntriesByEvent / MedallistsByEvent / FinalRanking / MedalStandings)")
        print("3: Eliminar carpetas vacías dentro de JSON_OUT_BBDD_EXTERNA")
        print("4: Borrar contenido de JSON_OUT_BBDD_EXTERNA")
        print("5: Salir")

        opcion = input("Ingrese el número de opción: ").strip()

        if opcion == "1":
            crear_carpetas()
        elif opcion == "2":
            exportar_json()
        elif opcion == "3":
            eliminar_incompletos()
        elif opcion == "4":
            borrar_carpetas()
        elif opcion == "5":
            print("Saliendo...")
            break
        else:
            print("Opción no válida.")
