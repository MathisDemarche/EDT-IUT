import requests
import shutil
from bs4 import BeautifulSoup
import re
import json

# Configuration
BASE_URL = "https://www.gpu-lr.fr/"
LOGIN_URL = BASE_URL + "sat/index.php"
POST_URL = BASE_URL + "sat/index.php?page_param=accueilsatellys.php"
EDT_URL = BASE_URL + "gpu/index.php"

NUM_ETUDIANT = "237624"
PASSWORD = "123"
SEMAINE = "42"
ANNEE = "2026"
COURSE_NAMES = {
    "SYS1": "Systèmes d'exploitation",
    "DEV1": "Initiation au développement",
    "BD1": "Introduction aux bases de données",
    "WEB1": "Développement d'interfaces web",
    "GPO1": "Gestion de projet et des organisations",
    "ECO1": "Économie",
    "MD1": "Mathématiques discrètes",
    "COM1": "Communication",
    "ANG1": "Anglais",
    "SAE1.5": "Recueil de besoins",
    "SAE1.3": "Installation d'un poste pour le développement",
    "ACCOMP": "Accompagnement",
}


def extraire_ue(texte):
    match = re.search(r"\bUE\s*([A-Z0-9][A-Z0-9._ -]*)", texte, re.IGNORECASE)
    if not match:
        return ""
    valeur = re.sub(r"\s+", " ", match.group(1)).strip(" -")
    return f"UE {valeur}" if valeur else ""


def extraire_nom_cours(texte):
    texte_normalise = texte.upper()
    for code, nom in COURSE_NAMES.items():
        if re.search(rf"\b{re.escape(code)}\b", texte_normalise):
            return nom
    valeur = re.sub(r"^\s*UE\s*(?:S\d+\s*)?", "", texte, flags=re.IGNORECASE)
    return valeur.strip(" -") or "Cours Informatique"

def parser_bloc_cours(texte_bloc):
    # 1. Extraction de l'horaire (ex: 13h45 a 15h45)
    heure_match = re.search(r'(\d{1,2}h\d{2}\s*a\s*\d{1,2}h\d{2})', texte_bloc, re.I)
    if not heure_match:
        return None
    
    h_brut = heure_match.group(1)
    parts_h = h_brut.lower().split(' a ')
    h_debut = parts_h[0].replace('h', ':')
    h_fin = parts_h[1].replace('h', ':')
    heure_str = f"{h_debut} - {h_fin}"
    heure_tri = h_debut

    # 2. Type de cours (CM, TD, TP, Autonomie)
    if "Autonomie" in texte_bloc:
        type_cours = "Autonomie"
    elif "TP" in texte_bloc:
        type_cours = "TP"
    elif "TD" in texte_bloc:
        type_cours = "TD"
    else:
        type_cours = "CM"

    # 3. Extraction propre de la salle via le libellé "Salle(s)"
    salle_match = re.search(r'Salle\(s\)\s*\|\s*([A-Z0-9-]+)', texte_bloc)
    if salle_match:
        salle = salle_match.group(1).replace('---', '').strip()
    else:
        salle_alt = re.search(r'\b(C\d{3}|D\d{3}[A-Z]*|D\d{3}(?:-Bis)?)\b', texte_bloc)
        salle = salle_alt.group(1) if salle_alt else "IUT"

    # 4. Extraction propre du professeur via le libellé "Enseignant(s)"
    prof_match = re.search(r'Enseignant\(s\)\s*\|\s*([A-Za-z]+)', texte_bloc)
    if prof_match:
        prof = prof_match.group(1).replace('---', '').strip()
    else:
        prof_alt = re.search(r'\b(JMBo|EmMo|CMa|RCh|PCr|CAla|EDu|CeLa|IMo|FAB)\b', texte_bloc)
        prof = prof_alt.group(1) if prof_alt else "Équipe pédagogique"

    # 5. Dictionnaire officiel des matières
    modules = {
        "SYS1": "Systèmes d'exploitation",
        "DEV1": "Initiation au développement",
        "BD1": "Introduction aux bases de données",
        "WEB1": "Développement d'interfaces web",
        "GPO1": "Gestion de projet et des organisations",
        "MD1": "Mathématiques discrètes",
        "COM1": "Communication",
        "ANG1": "Anglais",
        "SAE1.5": "Recueil de besoins",
        "SAE1.3": "Installation d'un poste pour le développement",
        "Accomp": "Accompagnement"
    }

    matiere_nom = extraire_nom_cours(texte_bloc)

    if matiere_nom == "Cours Informatique":
        if "DS MD1" in texte_bloc:
            matiere_nom = "Devoir sur table - Mathématiques discrètes"
        elif "DS DEV1" in texte_bloc:
            matiere_nom = "Devoir sur table - Initiation au développement"

    return {
        "matiere": matiere_nom,
        "cours": matiere_nom,
        "ue": extraire_ue(texte_bloc),
        "type": type_cours,
        "salle": salle,
        "prof": prof,
        "heure": heure_str,
        "heure_tri": heure_tri,
        "code_brut": texte_bloc[:40]
    }

def recuperer_et_parser_edt():
    session = requests.Session()
    print("1. Connexion à Satellys...")
    res_get = session.get(LOGIN_URL)
    soup = BeautifulSoup(res_get.text, 'html.parser')
    form = soup.find('form', {'name': 'entryform'})
    
    payload = {}
    if form:
        for inp in form.find_all('input'):
            name = inp.get('name')
            value = inp.get('value', '')
            if name:
                payload[name] = value

    payload['util'] = NUM_ETUDIANT
    payload['acct_pass'] = PASSWORD
    payload['modeconnect'] = 'connect'

    session.post(POST_URL, data=payload, allow_redirects=True)

    print(f"2. Téléchargement des cours de la semaine {SEMAINE}...")
    params = {
        "page_param": "fpetudiant.php",
        "semaine": SEMAINE,
        "ansemaine": ANNEE,
        "etudiant": NUM_ETUDIANT
    }
    res_edt = session.get(EDT_URL, params=params)
    
    soup_edt = BeautifulSoup(res_edt.text, 'html.parser')
    jours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    edt_structure = {j: [] for j in jours}

    current_jour = "Lundi"
    lignes = soup_edt.find_all('tr')
    
    for ligne in lignes:
        texte_ligne = ligne.get_text()
        for j in jours:
            if j in texte_ligne:
                current_jour = j
                break
                
        cellules = ligne.find_all(['td', 'th'])
        for cell in cellules:
            texte_cell = cell.get_text(separator=" | ", strip=True)
            
            # Si la cellule contient des blocs de cours, on les découpe par "S1_"
            if "Caractéristiques" in texte_cell:
                blocs = re.split(r'(?=\bS1_[A-Z0-9_]+)', texte_cell)
                for bloc in blocs:
                    if "Caractéristiques" in bloc:
                        cours_parsed = parser_bloc_cours(bloc)
                        if cours_parsed and cours_parsed not in edt_structure[current_jour]:
                            edt_structure[current_jour].append(cours_parsed)

    # Tri chronologique exact par jour
    for j in edt_structure:
        edt_structure[j].sort(key=lambda x: x["heure_tri"])

    return edt_structure

def generer_app_html(edt_data):
    json_donnees = json.dumps(edt_data, ensure_ascii=False)
    
    html_code = f"""<!DOCTYPE html>
<html lang="fr" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Satellys Pro - IUT La Rochelle</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <script defer src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js"></script>
    <script>
        tailwind.config = {{
            darkMode: 'class',
            theme: {{
                extend: {{
                    fontFamily: {{ sans: ['Plus Jakarta Sans', 'sans-serif'] }},
                    colors: {{ appcard: '#111d32' }}
                }}
            }}
        }}
    </script>
    <style>
        [x-cloak] {{ display: none !important; }}
        body {{ background-color: #090d16; color: #f8fafc; }}
        ::-webkit-scrollbar {{ display: none; }}
    </style>
</head>
<body class="min-h-screen flex flex-col font-sans select-none pb-24">
    <div x-data="edtApp()" class="w-full max-w-md mx-auto flex flex-col flex-grow shadow-2xl relative min-h-screen bg-[#0b1329]">
        
        <!-- HEADER -->
        <header class="bg-gradient-to-r from-teal-400 to-[#00b4d8] text-slate-900 px-5 pt-8 pb-5 rounded-b-[30px] shadow-lg flex flex-col gap-4">
            <div>
                <h1 class="text-2xl font-bold tracking-tight text-white drop-shadow-sm">Salut, Demarche Mathis!</h1>
                <p class="text-xs font-semibold text-teal-100 mt-0.5">Oct. 2026 › Semaine {SEMAINE}</p>
            </div>
            <div class="flex justify-between items-center gap-1 overflow-x-auto pt-2 pb-1">
                <template x-for="(dateObj, jour) in joursMapping" :key="jour">
                    <button @click="activeDay = jour"
                        :class="activeDay === jour ? 'bg-white text-slate-900 font-bold shadow-md scale-105' : 'text-teal-900/80 hover:text-white bg-teal-500/20'"
                        class="flex flex-col items-center justify-center py-2 px-3 rounded-2xl transition-all duration-200 min-w-[45px]">
                        <span class="text-[10px] uppercase font-bold" x-text="dateObj.lettre"></span>
                        <span class="text-sm font-extrabold mt-0.5" x-text="dateObj.chiffre"></span>
                    </button>
                </template>
            </div>
        </header>

        <!-- CONTENT -->
        <main class="flex-grow p-4 flex flex-col gap-4 overflow-y-auto">
            <div class="flex flex-col gap-3.5 w-full">
                <template x-for="c in edt[activeDay]" :key="c.code_brut">
                    <div class="rounded-2xl p-4 flex flex-col justify-between shadow-lg transition-transform hover:scale-[1.01] relative overflow-hidden"
                         :class="c.type === 'Autonomie' ? 'bg-gradient-to-r from-[#00b4d8] to-teal-500 text-slate-950 font-semibold' : 'bg-appcard border border-slate-800 text-white'">
                        
                        <div class="flex justify-between items-center mb-2">
                            <span class="text-xs font-extrabold px-2.5 py-1 rounded-lg bg-black/20 text-teal-300 backdrop-blur-sm" x-text="c.heure"></span>
                            <span class="font-extrabold text-xs tracking-wider uppercase px-2.5 py-1 rounded-lg bg-black/20 backdrop-blur-sm" x-text="c.type"></span>
                        </div>

                        <div class="text-base font-bold leading-snug my-1" x-text="c.matiere"></div>

                        <div class="flex justify-between items-center mt-3 pt-3 border-t border-white/10 text-xs">
                            <div class="flex items-center gap-1.5 font-medium opacity-90">
                                <span>📍</span> <span x-text="c.salle"></span>
                            </div>
                            <div class="flex items-center gap-1.5 font-medium opacity-90">
                                <span>👤</span> <span x-text="c.prof"></span>
                            </div>
                        </div>
                    </div>
                </template>

                <template x-if="edt[activeDay] && edt[activeDay].length === 0">
                    <div class="flex flex-col items-center justify-center py-24 text-slate-500 text-xs italic gap-1">
                        <span>☕ Aucun cours ce jour-ci</span>
                    </div>
                </template>
            </div>
        </main>

        <!-- DOCK IOS -->
        <nav class="fixed bottom-3 left-1/2 -translate-x-1/2 w-[90%] max-w-sm bg-[#131f38]/90 backdrop-blur-xl border border-slate-700/60 rounded-full px-6 py-3 shadow-2xl flex justify-around items-center z-50">
            <button class="flex flex-col items-center text-teal-400 gap-0.5"><span class="text-lg">📅</span><span class="text-[10px] font-bold">Cours</span></button>
            <button class="flex flex-col items-center text-slate-400 hover:text-slate-200 transition gap-0.5"><span class="text-lg">📋</span><span class="text-[10px] font-medium">Absences</span></button>
            <button class="flex flex-col items-center text-slate-400 hover:text-slate-200 transition gap-0.5"><span class="text-lg">🎓</span><span class="text-[10px] font-medium">Notes</span></button>
            <button class="flex flex-col items-center text-slate-400 hover:text-slate-200 transition gap-0.5"><span class="text-lg">👤</span><span class="text-[10px] font-medium">Profil</span></button>
        </nav>
    </div>

    <script>
        function edtApp() {{
            return {{
                activeDay: 'Lundi',
                joursMapping: {{
                    'Lundi': {{ lettre: 'L', chiffre: '12' }},
                    'Mardi': {{ lettre: 'M', chiffre: '13' }},
                    'Mercredi': {{ lettre: 'M', chiffre: '14' }},
                    'Jeudi': {{ lettre: 'J', chiffre: '15' }},
                    'Vendredi': {{ lettre: 'V', chiffre: '16' }}
                }},
                edt: {json_donnees}
            }}
        }}
    </script>
</body>
</html>
"""
    dynamic_script = r"""
    <script>
        function edtApp() {
            return {
                activeDay: 'Lundi',
                joursMapping: {
                    Lundi: { lettre: 'L', chiffre: '12' },
                    Mardi: { lettre: 'M', chiffre: '13' },
                    Mercredi: { lettre: 'M', chiffre: '14' },
                    Jeudi: { lettre: 'J', chiffre: '15' },
                    Vendredi: { lettre: 'V', chiffre: '16' }
                },
                semaine: __SEMAINE__,
                edtParSemaine: {},
                edt: __EDT_DATA__,
                async chargerEmploiDuTempsDynamique() {
                    const response = await fetch('/api/emploi-du-temps', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            numeroEtudiant: '__NUM_ETUDIANT__',
                            password: '__PASSWORD__',
                            semaine: '__SEMAINE__',
                            annee: '__ANNEE__'
                        })
                    });
                    if (!response.ok) throw new Error('Emploi du temps inaccessible.');
                    const data = await response.json();
                    if (typeof data.html !== 'string') throw new Error('Réponse invalide du proxy.');
                    this.edt = this.parserEmploiDuTemps(
                        new DOMParser().parseFromString(data.html, 'text/html')
                    );
                },
                convertirEvenements(events) {
                    const jours = ['Dimanche', 'Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'];
                    const result = Object.fromEntries(['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi'].map(jour => [jour, []]));
                    events.forEach(event => {
                        const start = this.parserDateIcal(event.dtstart);
                        const end = this.parserDateIcal(event.dtend);
                        if (!start || !end || !result[jours[start.getDay()]]) return;
                        const description = event.description || {};
                        const startTime = start.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
                        const endTime = end.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
                        result[jours[start.getDay()]].push({
                            matiere: event.summary || 'Cours Informatique',
                            type: /\bTP\b/i.test(event.summary) ? 'TP' : /\bTD\b/i.test(event.summary) ? 'TD' : 'CM',
                            salle: description.Salle || event.location || 'IUT',
                            prof: description.Prof || 'Équipe pédagogique',
                            heure: `${startTime} - ${endTime}`, heure_tri: startTime,
                            code_brut: event.uid || event.dtstart
                        });
                    });
                    Object.values(result).forEach(cours => cours.sort((a, b) => a.heure_tri.localeCompare(b.heure_tri)));
                    return result;
                },
                parserDateIcal(value) {
                    const match = String(value).match(/^(\d{4})(\d{2})(\d{2})T?(\d{2})?(\d{2})?/);
                    return match ? new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]), Number(match[4] || 0), Number(match[5] || 0)) : null;
                },
                parserEmploiDuTemps(document) {
                    const jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi'];
                    const result = Object.fromEntries(jours.map(jour => [jour, []]));
                    let currentDay = 'Lundi';
                    document.querySelectorAll('tr').forEach(row => {
                        const rowText = row.textContent || '';
                        const day = jours.find(jour => rowText.includes(jour));
                        if (day) currentDay = day;
                        row.querySelectorAll('td, th').forEach(cell => {
                            const text = (cell.textContent || '').replace(/\s+/g, ' ').trim();
                            if (!text.includes('Caractéristiques')) return;
                            text.split(/(?=\bS1_[A-Z0-9_]+)/).forEach(block => {
                                if (!block.includes('Caractéristiques')) return;
                                const course = this.parserBlocCours(block);
                                if (course && !result[currentDay].some(item => item.code_brut === course.code_brut)) {
                                    result[currentDay].push(course);
                                }
                            });
                        });
                    });
                    jours.forEach(jour => result[jour].sort((a, b) => a.heure_tri.localeCompare(b.heure_tri)));
                    return result;
                },
                parserBlocCours(text) {
                    const hour = text.match(/(\d{1,2}h\d{2}\s*a\s*\d{1,2}h\d{2})/i);
                    if (!hour) return null;
                    const [start, end] = hour[1].toLowerCase().split(/\s*a\s*/).map(value => value.replace('h', ':'));
                    const type = text.includes('Autonomie') ? 'Autonomie' : text.includes('TP') ? 'TP' : text.includes('TD') ? 'TD' : 'CM';
                    const room = text.match(/Salle\(s\)\s*(?:\|\s*)*([A-Z0-9-]+)/)
                        || text.match(/\b(C\d{3}|D\d{3}[A-Z]*|D\d{3}(?:-Bis)?)\b/);
                    const teacher = text.match(/Enseignant\(s\)\s*(?:\|\s*)*([A-Za-z]+)/)
                        || text.match(/\b(JMBo|EmMo|CMa|RCh|PCr|CAla|EDu|CeLa|IMo|FAB)\b/);
                    const modules = {
                        SYS1: "Systèmes d'exploitation", DEV1: 'Initiation au développement',
                        BD1: 'Introduction aux bases de données', WEB1: "Développement d'interfaces web",
                        GPO1: 'Gestion de projet et des organisations', MD1: 'Mathématiques discrètes',
                        COM1: 'Communication', ANG1: 'Anglais', 'SAE1.5': 'Recueil de besoins',
                        'SAE1.3': "Installation d'un poste pour le développement", Accomp: 'Accompagnement'
                    };
                    let subject = Object.entries(modules).find(([code]) => text.includes(code))?.[1] || 'Cours Informatique';
                    if (subject === 'Cours Informatique' && text.includes('DS MD1')) subject = 'Devoir sur table - Mathématiques discrètes';
                    if (subject === 'Cours Informatique' && text.includes('DS DEV1')) subject = 'Devoir sur table - Initiation au développement';
                    return {
                        matiere: subject, type, salle: (room?.[1] || 'IUT').replace('---', '').trim(),
                        prof: (teacher?.[1] || 'Équipe pédagogique').replace('---', '').trim(),
                        heure: `${start} - ${end}`, heure_tri: start, code_brut: text.slice(0, 40)
                    };
                }
            };
        }
    </script>
    """
    dynamic_script = (dynamic_script
                      .replace('__SEMAINE__', SEMAINE)
                      .replace('__ANNEE__', ANNEE)
                      .replace('__NUM_ETUDIANT__', NUM_ETUDIANT)
                      .replace('__PASSWORD__', PASSWORD)
                      .replace('__EDT_DATA__', json_donnees))
    script_start = html_code.rfind('    <script>\n        function edtApp()')
    script_end = html_code.find('    </script>', script_start) + len('    </script>')
    if script_start < 0 or script_end <= len('    </script>'):
        raise RuntimeError("Bloc JavaScript edtApp introuvable dans le modèle HTML.")
    html_code = html_code[:script_start] + dynamic_script.rstrip() + html_code[script_end:]
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filename = os.path.join(
        project_root,
        "app",
        "frontend",
        f"edt_final_satellys_semaine_{SEMAINE}.html",
    )
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_code)
    shutil.copyfile(filename, os.path.join(project_root, "app", "frontend", "index.html"))
    print(f"✨ Emploi du temps parfait généré sous : '{filename}' !")

if __name__ == "__main__":
    donnees = recuperer_et_parser_edt()
    if donnees:
        generer_app_html(donnees)