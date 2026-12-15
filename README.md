# Satellys Pro

Application web mobile pour l'emploi du temps, les absences et les notes de l'IUT de La Rochelle.

## Architecture

```text
app/
  backend/proxy.py                 Point de démarrage du serveur
  backend/config.py                URLs de services et réglages partagés
  backend/runtime_state.py         Caches partagés entre routes API
  backend/http_handler.py          Transport HTTP, cookies et en-têtes
  backend/api_routes.py            Dispatch des routes HTTP
  backend/session_routes.py        État de connexion et déconnexion
  backend/browser_sessions.py      Cookies et persistance de la connexion
  backend/planning_routes.py       Devoirs et marquages DS
  backend/planning_validation.py   Validation des champs de devoirs et DS
  backend/student_data_routes.py   EDT, absences et notes
  backend/gpu_parsers.py           Analyse des absences et calendriers GPU
  backend/gpu_client.py            Connexion GPU, profil et récupération d'absences
  backend/schedule_service.py      Récupération et cache court de l'EDT GPU
  backend/storage.py               Sessions chiffrées, devoirs et marquages DS
  backend/calypso_client.py        Connexion Calypso et appels de données
  backend/grades.py                Normalisation des notes et moyennes
  frontend/index.html              Structure HTML et liaisons Alpine.js
  frontend/app.js                  État et comportements du frontend
  frontend/modules/                Catalogue, calendrier, thème, notes, devoirs et absences
  frontend/app.css                 Thèmes et mises en page
  frontend/sw.js                   Cache PWA et événements hors ligne
docs/architecture.md               Découpage actuel et étapes de migration
tools/generate_schedule.py         Générateur historique de l'interface
bots/ticket_panel.py               Bot Discord indépendant
references/                        Snapshots de référence non exécutés
deploy/azure/                      Service Linux pour VM Azure + Tailscale
```

Le frontend reste volontairement en HTML/Alpine.js. Aucune migration React/Vue n'est nécessaire.

## Lancer sous Windows

Depuis `z:\test` :

```powershell
python .\app\backend\proxy.py
```

Ouvrir ensuite :

```text
http://localhost:8000/app/frontend/index.html
```

Cette adresse ouvre directement l'application et évite une redirection intermédiaire qui peut provoquer un flash noir/blanc dans Safari. L'ancien chemin `/app/frontend/edt_final_satellys_semaine_42.html` reste compatible.

### Accès depuis un iPhone sur le même Wi-Fi

Le proxy écoute sur toutes les interfaces réseau du PC. Pour connaître l'adresse
locale du PC :

```powershell
Get-NetIPAddress -AddressFamily IPv4 |
  Where-Object { $_.IPAddress -notlike '127.*' -and $_.PrefixOrigin -ne 'WellKnown' } |
  Select-Object IPAddress,InterfaceAlias
```

Depuis l'iPhone connecté au même Wi-Fi, ouvrir :

```text
http://IP-DU-PC:8000/app/frontend/index.html
```

Autoriser Python sur les réseaux privés dans le pare-feu Windows si l'iPhone ne
parvient pas à joindre la page. Pour un accès public ou hors du Wi-Fi, utiliser
plutôt VS Code Port Forwarding : une IP locale ne fonctionne pas depuis Internet.

Pour un accès depuis un iPhone sur le même réseau ou via VS Code Port Forwarding, transférer le port `8000` et ouvrir `/app/frontend/index.html`.

Après toute modification du proxy, redémarrer le processus Python afin de charger la nouvelle version :

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen | ForEach-Object {
  Stop-Process -Id $_.OwningProcess
}
python .\app\backend\proxy.py
```

## Installer la PWA sur iPhone

1. Servir l'application en HTTPS (un port forward VS Code convient pour tester).
2. Ouvrir l'URL dans Safari.
3. Utiliser **Partager → Sur l'écran d'accueil**.
4. L'application démarre ensuite en mode standalone.

Le shell PWA, ses styles et Alpine.js sont servis depuis le dépôt et mis en cache par le service worker. Après une première ouverture en ligne, l’emploi du temps, les devoirs et les évaluations confirmées sont conservés localement pour consultation hors ligne. Les identifiants ne sont pas enregistrés dans cette copie. L’édition et la synchronisation nécessitent le serveur ; les rappels locaux et la comparaison de changements d’EDT s’exécutent lorsque l’application est ouverte.

Les devoirs sont classés par matière, puis supprimés après la fin de leur date d’échéance. Le serveur les purge à minuit (heure de Paris) ; l’application actualise aussi la liste quand elle est ouverte.

Pour reconstruire les fichiers statiques après une modification de l’interface :

```bash
npm install
npm run build:frontend
```

Le CSS compilé et le fichier Alpine.js local sont versionnés avec l’application ; Node.js n’est pas requis sur le serveur Azure.

## Hébergement Azure et restauration GitHub

Le proxy Python reste nécessaire pour l’emploi du temps, les absences et les notes.
Le Pack GitHub Education donne accès à Azure for Students sous forme de crédits, pas à
un VPS gratuit permanent. Pour conserver le caractère privé de Satellys, cette
configuration lance le proxy uniquement sur `127.0.0.1` dans la VM, puis le
partage avec **Tailscale Serve** en HTTPS, uniquement aux appareils de ton
réseau Tailscale. N’ouvre pas les ports web 80, 443 ou 8000 dans le pare-feu
Azure ; garde uniquement SSH restreint à ton adresse IP.

1. Active l’offre Azure for Students et vérifie tes crédits et limites de VM.
   Les crédits sont de 100 $ pour 12 mois et peuvent être renouvelés si tu
   restes étudiant ; configure un budget/une alerte dans Azure.
2. Crée une VM Ubuntu, en n’autorisant que SSH depuis ton adresse IP. Aucun
   service web ne doit être exposé directement sur son adresse publique.
3. Installe Git et Tailscale sur la VM, puis connecte-la à ton compte :

   ```bash
   sudo apt-get update
   sudo apt-get install -y git curl
   curl -fsSL https://tailscale.com/install.sh | sh
   sudo tailscale up
   ```

   Installe aussi Tailscale sur ton téléphone et connecte les deux appareils au
   même compte/réseau.
4. Crée une clé SSH dédiée sur la VM :

   ```bash
   mkdir -p ~/.ssh && chmod 700 ~/.ssh
   ssh-keygen -t ed25519 -f ~/.ssh/satellys_github -N ""
   cat ~/.ssh/satellys_github.pub
   ```

   Ajoute la clé publique comme **Deploy key en lecture seule** dans
   `Settings → Deploy keys` du dépôt GitHub privé, puis ajoute ce bloc à
   `~/.ssh/config` :

   ```sshconfig
   Host github.com
       IdentityFile ~/.ssh/satellys_github
       IdentitiesOnly yes
   ```

   ```bash
   chmod 600 ~/.ssh/config
   ```

5. Depuis la VM, clone ce dépôt privé dans `/opt/satellys` :

   ```bash
   sudo mkdir -p /opt/satellys
   sudo chown "$USER":"$USER" /opt/satellys
   git clone git@github.com:TON-COMPTE/TON-DEPOT.git /opt/satellys
   ```

6. Installe et démarre le service Python :

   ```bash
   sudo bash /opt/satellys/deploy/azure/install.sh
   ```

7. Publie le proxy uniquement dans ton réseau Tailscale :

   ```bash
   sudo tailscale serve --bg 8000
   ```

   La commande affiche l’adresse HTTPS privée de la VM. Si Tailscale demande
   d’activer HTTPS/MagicDNS, accepte cette configuration dans ton compte.
8. Ouvre `https://NOM-DE-LA-VM.TON-TAILNET.ts.net/app/frontend/index.html` sur
   ton téléphone après avoir connecté Tailscale.

La VM utilise GitHub comme source de référence. Ne modifie pas les fichiers
directement dans `/opt/satellys` : publie une version testée sur la branche
`main`, puis lance le déploiement sur la VM :

```bash
sudo /opt/satellys/deploy/azure/deploy.sh
```

Le script crée une copie de la configuration Nginx et du service dans
`/var/backups/satellys`, télécharge `origin/main`, vérifie le Python, redémarre
Satellys et contrôle `/api/health`. En cas d'échec, il revient automatiquement
à la révision précédente.

Pour restaurer une version précise :

```bash
git -C /opt/satellys log --oneline --all
sudo /opt/satellys/deploy/azure/restore.sh COMMIT
```

La première conversion de la VM existante en clone Git est réalisée une seule
fois ; ensuite ces deux commandes suffisent pour déployer ou restaurer.

### Sessions et devoirs

Après cette mise à jour, une connexion Satellys/Calypso reste valide pendant
30 jours après sa dernière utilisation, y compris après le redémarrage de la
VM ou une mise à jour. Le navigateur ne conserve qu’un cookie sécurisé ; les
identifiants nécessaires à la reconnexion sont chiffrés côté serveur dans
`/var/lib/satellys`, hors du dépôt Git. Le bouton **Déconnexion** révoque
immédiatement cette session sur le serveur.

Les devoirs ajoutés dans l’application sont enregistrés au même endroit et
séparés par compte étudiant. Chaque déploiement conserve aussi une copie
chiffrée de cet état dans `/var/backups/satellys`. Ne versionne jamais ce
dossier sur GitHub : il contient la clé qui protège les sessions.

Azure désactive l’abonnement lorsque les crédits sont épuisés, sauf si tu
choisis explicitement de passer en paiement à l’usage. Le serveur reste une VM
payante potentielle hors des quotas/crédits Azure ; surveille le coût réel dans
le portail Azure.

## API distante pour Capacitor

Le frontend utilise la même origine par défaut. Pour une application Capacitor chargée depuis `capacitor://localhost`, définir avant le chargement :

```js
localStorage.setItem('satellys.apiBaseUrl', 'https://URL-DU-BACKEND');
```

Le backend doit être accessible depuis l'iPhone ; les requêtes inter-origines sont limitées à l'origine Capacitor locale configurée. Le mode PWA via l'URL du proxy est plus simple et fonctionne sans cette configuration.

## Préparer Capacitor

Après installation de Node.js :

```powershell
npm install
npm run pwa:check
npx cap sync
```

La commande `npx cap add ios` et la compilation Xcode nécessitent macOS et Xcode. Elles ne peuvent pas être exécutées sous Windows. Le projet peut toutefois être synchronisé ici puis ouvert sur un Mac ou un service CI macOS.

## Vérifications

```powershell
npm run pwa:check
```

Le proxy Python reste indispensable pour les données dynamiques Satellys et Calypso.
