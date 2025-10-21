#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import re
import shutil
import pymysql
from collections import defaultdict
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
            cursorclass=pymysql.cursors.DictCursor,
            charset="utf8mb4"
        )
        print("✅ Conexión establecida.")
        return conn
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return None

# =========================
#  HELPERS
# =========================
OUT_ROOT = "JSON_OUT"

def iso_date(yyyymmdd):
    if not yyyymmdd:
        return None
    s = str(yyyymmdd)
    if len(s) != 8 or not s.isdigit():
        return None
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"

def medal_code_from_rank(r):
    try:
        r = int(r)
    except:
        return "ME_NONE"
    return {1:"ME_GOLD", 2:"ME_SILVER", 3:"ME_BRONZE"}.get(r, "ME_NONE")

def ensure_disc_dir(discipline_code):
    path = os.path.join(OUT_ROOT, f"discipline={discipline_code}")
    os.makedirs(path, exist_ok=True)
    return path

def parse_full_name(full_name):
    """Separar apellidos y nombres de un nombre completo"""
    if not full_name:
        return "", ""
    parts = full_name.strip().split()
    if len(parts) <= 1:
        return full_name, ""
    surname = parts[0]
    given_name = " ".join(parts[1:])
    return surname, given_name

def get_initials(name):
    """Obtener iniciales de un nombre"""
    if not name:
        return ""
    parts = [part[0].upper() for part in name.split() if part]
    if len(parts) == 1:
        return parts[0] + "."
    return ". ".join(parts) + "."

def generate_name_formats(full_name):
    """Generar todos los formatos de nombre necesarios"""
    if not full_name:
        return {
            "PrintName": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "TVName": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "SCBName": {"L1": "", "S1": "", "L2": "", "S2": ""},
            "IOCName": {"L1": "", "S1": ""}
        }
    surname, given_name = parse_full_name(full_name)
    initials = get_initials(given_name)

    # Formato APELLIDO Nombre (apellido en mayúsculas)
    surname_upper = surname.upper()
    print_l1 = f"{surname_upper} {given_name}".strip()
    print_s1 = f"{surname_upper} {initials}".strip() if initials else surname_upper
    tv_l1 = f"{given_name} {surname_upper}".strip() if given_name else surname_upper
    tv_s1 = f"{initials}. {surname_upper}".strip() if initials else surname_upper
    scb_l1 = print_l1
    scb_s1 = print_s1
    return {
        "PrintName": {"L1": print_l1, "S1": print_s1, "L2": print_l1, "S2": print_s1},
        "TVName": {"L1": tv_l1, "S1": tv_s1, "L2": tv_l1, "S2": tv_s1},
        "SCBName": {"L1": scb_l1, "S1": scb_s1, "L2": scb_l1, "S2": scb_s1},
        "IOCName": {"L1": print_l1, "S1": print_l1}
    }

# =========================
#  CARGAS DE MAPAS
# =========================
def obtener_nombres_atletas(cur):
    cur.execute("SELECT CODATH, name FROM Athletes")
    return {row['CODATH']: row['name'] for row in cur.fetchall()}

def obtener_nocs(cur):
    cur.execute("SELECT CODNOC, name FROM NOC")
    return {row['CODNOC']: row['name'] for row in cur.fetchall()}

def obtener_disciplinas(cur):
    cur.execute("SELECT CODDISC, name FROM Disciplines")
    return {row['CODDISC']: row['name'] for row in cur.fetchall()}

def obtener_eventos(cur):
    cur.execute("SELECT CODEVENT, name, Gender FROM Event")
    gmap = {}
    emap = {}
    for row in cur.fetchall():
        gmap[row['CODEVENT']] = row.get('Gender', 'M') or 'M'
        emap[row['CODEVENT']] = row.get('name') or ''
    return gmap, emap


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

# Cache para optimizar limpieza de championship
_championship_cache = {}

def clean_championship(championship):
    """Limpiar Championship para que solo contenga caracteres alfanuméricos"""
    if not championship:
        return "GAME2023"

    # Usar cache para evitar procesamiento repetido
    if championship in _championship_cache:
        return _championship_cache[championship]

    # Usar regex para remover caracteres no alfanuméricos (mucho más rápido)
    clean_champ = re.sub(r'[^a-zA-Z0-9]', '', championship)

    result = clean_champ if clean_champ else "GAME2023"
    _championship_cache[championship] = result
    return result

def get_common_fields(championship):
    """Generar campos comunes para todos los JSONs"""
    year = "2023"  # default

    # Extraer año del championship original (ej: "2011-SHE-CHN" -> "2011")
    if championship and "-" in championship:
        year_part = championship.split("-")[0]
        if year_part.isdigit():
            year = year_part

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

    # Si es más largo, cortar a 20
    if len(code) > 20:
        return code[:20]

    # Si es más corto, rellenar con guiones hasta 20
    if len(code) < 20:
        return code + "-" * (20 - len(code))

    # Si es exactamente 20, devolver tal como está
    return code

def format_event_code(event_code: str, event_name: str = "") -> str:
    """Formatear código de evento estilo RSC (aprox)"""
    if not event_code:
        return ensure_20_chars("")

    # Si ya está formateado, asegurar 20 chars y devolver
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

    # Limpiar código de disciplina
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
    conn = conectar_mysql()
    if not conn:
        return
    with conn.cursor() as cur:
        cur.execute("""
            SELECT DISTINCT discipline_cod
            FROM Medals
            WHERE discipline_cod IS NOT NULL AND discipline_cod <> ''
        """)
        rows = cur.fetchall()
        os.makedirs(OUT_ROOT, exist_ok=True)
        for r in rows:
            d = r['discipline_cod']
            path = ensure_disc_dir(d)
            print(f"🗂️  Carpeta creada: {path}")
    conn.close()
    print("✅ Proceso de creación de carpetas finalizado.")

# =========================
#  CONSTRUCCIÓN DE JSON
# =========================
def json_entries_by_event(game_code, discipline, event_code, ev_desc, sex, rows, noc_map, names_map, team_flag):
    org_to_competitors = defaultdict(list)
    for m in rows:
        noc = (m.get('noc_cod') or "").strip()
        ctry_name = noc_map.get(noc, noc)
        full_name = names_map.get(m.get('athlete_cod'), "")
        name_formats = generate_name_formats(full_name)
        comp = {
            "Reg": str(m.get('id_medal') or ""),
            "Bib": "",
            "Org": noc,
            "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
            "Gender": sex or "M",
            "Category": "",
            "PrintName": name_formats["PrintName"],
            "TVName": name_formats["TVName"],
            "SCBName": name_formats["SCBName"],
            "Function": "",  # No tenemos este dato en BD
            "FuncDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},  # No tenemos este dato
            "BirthDate": "",  # No tenemos fechas de nacimiento en BD
            "Seed": 0,
            "Status": "",
            "Rk": str(m.get('posicion') or ""),
            "RkEq": m.get('posicion') and str(m.get('posicion')).endswith('T'),
            "RkPo": int(m.get('posicion')) if str(m.get('posicion', '')).isdigit() else 0,
            "WLT": "",
            "Result": str(m.get('resultado') or ""),
            "ResDetail": "",
            "IRM": "OK",  # Podemos asumir OK por defecto
            "Qualified": False,
            "RecordInd": "",
            "Members": [],
            "Extensions": []  # No tenemos datos adicionales
        }
        org_to_competitors[noc].append(comp)

    organisations = []
    for noc, comps in sorted(org_to_competitors.items()):
        ctry_name = noc_map.get(noc, noc)
        org_desc = {"L1": ctry_name, "S1": "", "L2": ctry_name, "S2": ""}
        organisations.append({"Org": noc, "OrgDesc": org_desc, "Competitors": comps})

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "EntriesByEvent"
    }

    # Agregar campos comunes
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
        "Extensions": [],
        "Organisations": organisations
    })

    return result

def json_medallists_by_event(game_code, discipline, event_code, ev_desc, sex, rows, noc_map, names_map, team_flag=False):
    comps = []
    if team_flag:
        # Agrupar por NOC (solo medallas 1,2,3)
        noc_groups = defaultdict(list)
        for m in rows:
            medal_rank = m.get('posicion') or m.get('medalla') or m.get('MedalRank')
            try:
                mr_int = int(medal_rank)
            except (TypeError, ValueError):
                continue
            if mr_int not in (1, 2, 3):
                continue
            noc = (m.get('noc_cod') or "").strip()
            noc_groups[noc].append(m)

        for noc, noc_rows in noc_groups.items():
            first_row = noc_rows[0]
            medal_rank = first_row.get('posicion') or first_row.get('medalla') or first_row.get('MedalRank')
            mr_int = int(medal_rank)
            mcode = medal_code_from_rank(mr_int)
            ctry_name = noc_map.get(noc, noc)
            members = []
            team_officials = []

            # Solo crear miembros si tenemos atletas con datos válidos
            for m in noc_rows:
                athlete_cod = m.get('athlete_cod')
                id_medal = m.get('id_medal')

                # Solo agregar si tenemos datos válidos del atleta
                if athlete_cod and id_medal:
                    full_name = names_map.get(athlete_cod, "")
                    if full_name:  # Solo si tenemos el nombre del atleta
                        name_formats = generate_name_formats(full_name)
                        member = {
                            "Reg": str(id_medal),
                            "Bib": "",
                            "Org": noc,
                            "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                            "Gender": sex or "M",
                            "Category": "1",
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
                "Date": "",
                "Medal": mcode,
                "MedalDesc": {
                    "L1": {"ME_GOLD":"Gold","ME_SILVER":"Silver","ME_BRONZE":"Bronze"}.get(mcode,""),
                    "S1": {"ME_GOLD":"G","ME_SILVER":"S","ME_BRONZE":"B"}.get(mcode,""),
                    "L2": {"ME_GOLD":"Oro","ME_SILVER":"Plata","ME_BRONZE":"Bronce"}.get(mcode,""),
                    "S2": {"ME_GOLD":"O","ME_SILVER":"P","ME_BRONZE":"B"}.get(mcode,"")
                },
                "Phase": "----",
                "Order": mr_int,
                "Unit": "",
                "Reg": str(first_row.get('id_medal') or ""),
                "Bib": "",
                "Org": noc,
                "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "Gender": sex or "M",
                "Category": "1",
                "PrintName": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "TVName": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "SCBName": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "Members": members,
                "TeamOfficials": team_officials
            }
            comps.append(team_comp)
    else:
        # Eventos individuales (solo medallas 1,2,3)
        for m in rows:
            medal_rank = m.get('posicion') or m.get('medalla') or m.get('MedalRank')
            try:
                mr_int = int(medal_rank)
            except (TypeError, ValueError):
                continue
            if mr_int not in (1, 2, 3):
                continue
            mcode = medal_code_from_rank(mr_int)
            noc = (m.get('noc_cod') or "").strip()
            ctry_name = noc_map.get(noc, noc)
            full_name = names_map.get(m.get('athlete_cod'), "")
            name_formats = generate_name_formats(full_name)
            comp = {
                "Date": "",
                "Medal": mcode,
                "MedalDesc": {
                    "L1": {"ME_GOLD":"Gold","ME_SILVER":"Silver","ME_BRONZE":"Bronze"}.get(mcode,""),
                    "S1": {"ME_GOLD":"G","ME_SILVER":"S","ME_BRONZE":"B"}.get(mcode,""),
                    "L2": {"ME_GOLD":"Oro","ME_SILVER":"Plata","ME_BRONZE":"Bronce"}.get(mcode,""),
                    "S2": {"ME_GOLD":"O","ME_SILVER":"P","ME_BRONZE":"B"}.get(mcode,"")
                },
                "Phase": "----",
                "Order": mr_int,
                "Unit": "",
                "Reg": str(m.get('id_medal') or ""),
                "Bib": "",
                "Org": noc,
                "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
                "Gender": sex or "M",
                "Category": "1",
                "PrintName": name_formats["PrintName"],
                "TVName": name_formats["TVName"],
                "SCBName": name_formats["SCBName"],
                "Members": [],
                "TeamOfficials": []
            }
            comps.append(comp)

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "MedallistsByEvent"
    }

    # Agregar campos comunes
    common_fields = get_common_fields(game_code)
    result.update(common_fields)

    result.update({
        "Parameter": event_code,
        "EvDesc": {"L1": ev_desc, "S1": ev_desc, "AL1": ev_desc, "L2": ev_desc, "S2": ev_desc, "AL2": ev_desc},
        "Category": "",
        "CategoryDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
        "ByPhase": False,
        "Phases": [],
        "Competitors": comps
    })

    return result

def json_final_ranking(game_code, discipline, event_code, ev_desc, sex, rows, noc_map, names_map, team_flag):
    comps = []
    for m in rows:
        rk = m.get('posicion') or m.get('Rank')
        if not rk:
            continue
        noc = (m.get('noc_cod') or "").strip()
        ctry_name = noc_map.get(noc, noc)
        full_name = names_map.get(m.get('athlete_cod'), "")
        name_formats = generate_name_formats(full_name)
        surname, given_name = parse_full_name(full_name)
        rkpos = m.get('RankPosition') or m.get('posicion')
        medal_info = get_medal_info(rk)
        comp = {
            "Reg": str(m.get('id_medal') or ""),
            "Bib": "",
            "Org": noc,
            "OrgDesc": {"L1": ctry_name, "S1": ctry_name, "L2": ctry_name, "S2": ctry_name},
            "Gender": sex or "M",
            "Category": "1",
            "PrintName": name_formats["PrintName"],
            "TVName": name_formats["TVName"],
            "SCBName": name_formats["PrintName"],
            "Rk": str(rk),
            "RkEq": str(rk).endswith('T'),
            "RkPo": int(rkpos) if str(rkpos).isdigit() else 0,
            "Result": str(m.get('resultado') or ""),
            "Diff": "",
            "TypeRes": "",
            "IRM": "OK",
            "Seeding": "",
            "Medal": medal_info["Medal"],
            "MedalDesc": medal_info["MedalDesc"],
            "Played": "0",
            "Won": "0",
            "Lost": "0",
            "Tied": "0",
            "For": "0",
            "Against": "0",
            "Average": "0,00",
            "WinRatio": "0,0",
            "PtsFor": "0",
            "PtsAgainst": "0",
            "PtsAverage": "0,00",
            "Extensions": [],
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

    # Agregar campos comunes
    common_fields = get_common_fields(game_code)
    result.update(common_fields)

    result.update({
        "Parameter": event_code,
        "EvKey": event_code,
        "EvDesc": {"L1": ev_desc, "S1": ev_desc, "L2": ev_desc, "S2": ev_desc},
        "Category": "",
        "CategoryDesc": {"L1": "", "S1": "", "L2": "", "S2": ""},
        "Team": bool(team_flag),
        "PhaseStats": [],
        "Extensions": [],
        "Competitors": comps
    })

    return result

# ===== MEDAL STANDINGS (por disciplina/campeonato) =====
def json_medal_standings(game_code, discipline, rows, gender_map, noc_map):
    # Contar medallas por NOC y género (optimizado con dict simple)
    tally = {}

    # Pre-procesar medallas válidas (filtro en una pasada)
    for m in rows:
        noc = m.get('noc_cod', '').strip()
        event_cod = m.get('event_cod')
        mr = m.get('posicion')

        # Validación rápida (sin continue anidados)
        if not (noc and event_cod and mr):
            continue

        try:
            mr_int = int(mr)
        except (TypeError, ValueError):
            continue

        if mr_int not in (1, 2, 3):
            continue

        # Inicializar contador si no existe
        if noc not in tally:
            tally[noc] = {
                "GoldMen": 0, "SilverMen": 0, "BronzeMen": 0, "TotalMen": 0,
                "GoldWomen": 0, "SilverWomen": 0, "BronzeWomen": 0, "TotalWomen": 0,
                "GoldMixed": 0, "SilverMixed": 0, "BronzeMixed": 0, "TotalMixed": 0
            }

        # Determinar género y contar
        gender = gender_map.get(event_cod, "M")
        suffix = "Men" if gender == "M" else ("Women" if gender == "W" else "Mixed")
        counts = tally[noc]

        if mr_int == 1:
            counts[f"Gold{suffix}"] += 1
        elif mr_int == 2:
            counts[f"Silver{suffix}"] += 1
        else:
            counts[f"Bronze{suffix}"] += 1
        counts[f"Total{suffix}"] += 1

    # Calcular totales generales
    totals = {
        "GoldMen": 0, "SilverMen": 0, "BronzeMen": 0, "TotalMen": 0,
        "GoldWomen": 0, "SilverWomen": 0, "BronzeWomen": 0, "TotalWomen": 0,
        "GoldMixed": 0, "SilverMixed": 0, "BronzeMixed": 0, "TotalMixed": 0,
        "TotalGold": 0, "TotalSilver": 0, "TotalBronze": 0, "TotalTotal": 0
    }

    organisations = []
    for noc, counts in tally.items():
        # Calcular totales por país
        total_gold = counts["GoldMen"] + counts["GoldWomen"] + counts["GoldMixed"]
        total_silver = counts["SilverMen"] + counts["SilverWomen"] + counts["SilverMixed"]
        total_bronze = counts["BronzeMen"] + counts["BronzeWomen"] + counts["BronzeMixed"]
        total_total = total_gold + total_silver + total_bronze

        ctry_name = noc_map.get(noc, noc)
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

        # Sumar a totales generales (más eficiente)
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

    # Totales finales
    totals["TotalGold"] = totals["GoldMen"] + totals["GoldWomen"] + totals["GoldMixed"]
    totals["TotalSilver"] = totals["SilverMen"] + totals["SilverWomen"] + totals["SilverMixed"]
    totals["TotalBronze"] = totals["BronzeMen"] + totals["BronzeWomen"] + totals["BronzeMixed"]
    totals["TotalTotal"] = totals["TotalGold"] + totals["TotalSilver"] + totals["TotalBronze"]

    # Ordenar por Gold, luego Silver, luego Bronze
    organisations.sort(key=lambda x: (-x["TotalGold"], -x["TotalSilver"], -x["TotalBronze"], -x["TotalTotal"], x["Org"]))

    # Asignar rankings
    for i, org in enumerate(organisations, 1):
        org["Rk"] = str(i)
        org["RkPo"] = i
        org["RkByTotal"] = str(i)  # Simplificado - misma lógica
        org["RkPoByTotal"] = i

    result = {
        "Discipline": discipline,
        "Championship": clean_championship(game_code),
        "Name": "MedalStandings"
    }

    # Agregar campos comunes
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
    conn = conectar_mysql()
    if not conn:
        return

    with conn.cursor() as cur:
        names_map = obtener_nombres_atletas(cur)
        noc_map   = obtener_nocs(cur)
        disc_map  = obtener_disciplinas(cur)
        gender_map, event_desc_map = obtener_eventos(cur)

        cur.execute("SELECT * FROM Medals")
        rows = cur.fetchall()
        print(f"📦 Preparando JSON para {len(rows)} registros...")

        grp = defaultdict(lambda: defaultdict(list))
        by_game_disc = defaultdict(list)

        for m in rows:
            codgame = m.get('CODGAME')
            disc    = m.get('discipline_cod')
            evt     = m.get('event_cod')
            if not codgame or not disc or not evt:
                continue
            grp[(codgame, disc)][evt].append(m)
            by_game_disc[(codgame, disc)].append(m)

        os.makedirs(OUT_ROOT, exist_ok=True)
        print(f"🗂️ Procesando {len(grp)} combinaciones disciplina/juego...")

        for (codgame, disc), events in grp.items():
            print(f"🏃 Procesando {disc} para {codgame}...")
            disc_dir = ensure_disc_dir(disc)

            # MedalStandings una vez por disciplina/juego
            standings_obj = json_medal_standings(codgame, disc, by_game_disc[(codgame, disc)], gender_map, noc_map)
            with open(os.path.join(disc_dir, f"{disc}_MedalStandings_{disc}.json"), "w", encoding="utf-8-sig") as f:
                json.dump(standings_obj, f, ensure_ascii=False, indent=4)

            # Procesar eventos en lotes para mejorar rendimiento
            event_count = len(events)
            for idx, (event_code, ev_rows) in enumerate(events.items(), 1):
                if idx % 10 == 0 or idx == event_count:
                    print(f"  📋 Procesando evento {idx}/{event_count}: {event_code}")

                # Filtrar filas válidas solo una vez
                valid_rows = [x for x in ev_rows if x.get('athlete_cod')]
                if not valid_rows:
                    continue

                # Pre-calcular valores comunes
                sex = gender_map.get(event_code, "M")
                ev_desc = event_desc_map.get(event_code, event_code)
                formatted_event_code = format_event_code(event_code, ev_desc)
                team_flag = is_team_event(event_code, ev_desc)

                # Generar todos los JSONs para este evento
                entries_obj = json_entries_by_event(
                    codgame, disc, formatted_event_code, ev_desc, sex, valid_rows, noc_map, names_map, team_flag
                )

                medals_obj = json_medallists_by_event(
                    codgame, disc, formatted_event_code, ev_desc, sex, ev_rows, noc_map, names_map, team_flag
                )

                ranking_obj = json_final_ranking(
                    codgame, disc, formatted_event_code, ev_desc, sex, ev_rows, noc_map, names_map, team_flag
                )

                # Escribir archivos con nombres correctos y BOM UTF-8
                with open(os.path.join(disc_dir, f"{disc}_EntriesByEvent_{formatted_event_code}.json"), "w", encoding="utf-8-sig") as f:
                    json.dump(entries_obj, f, ensure_ascii=False, indent=4)

                with open(os.path.join(disc_dir, f"{disc}_MedallistsByEvent_{formatted_event_code}.json"), "w", encoding="utf-8-sig") as f:
                    json.dump(medals_obj, f, ensure_ascii=False, indent=4)

                with open(os.path.join(disc_dir, f"{disc}_FinalRanking_{formatted_event_code}.json"), "w", encoding="utf-8-sig") as f:
                    json.dump(ranking_obj, f, ensure_ascii=False, indent=4)

            print(f"✅ {disc} completado ({event_count} eventos).")

    conn.close()
    print("✅ Exportación JSON finalizada.")

# =========================
#  LIMPIEZA
# =========================
def borrar_carpetas():
    json_out_dir = os.path.join(os.getcwd(), OUT_ROOT)
    if not os.path.exists(json_out_dir):
        print("⚠️ La carpeta JSON_OUT no existe.")
        return
    if not os.path.isdir(json_out_dir):
        print("⚠️ JSON_OUT no es una carpeta válida.")
        return
    for name in os.listdir(json_out_dir):
        path = os.path.join(json_out_dir, name)
        if os.path.isdir(path):
            shutil.rmtree(path)
            print(f"🗑️ Carpeta borrada: {path}")
        elif os.path.isfile(path):
            os.remove(path)
            print(f"🗑️ Archivo borrado: {path}")
    print("✅ Proceso de borrado de JSON_OUT finalizado.")

def eliminar_incompletos():
    base = os.path.join(os.getcwd(), OUT_ROOT)
    if not os.path.isdir(base):
        print("⚠️ No existe JSON_OUT todavía.")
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
        print("1: Crear carpetas por disciplina (discipline=XXX)")
        print("2: Generar JSON (EntriesByEvent / MedallistsByEvent / FinalRanking / MedalStandings)")
        print("3: Eliminar carpetas vacías dentro de JSON_OUT")
        print("4: Borrar contenido de JSON_OUT")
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
