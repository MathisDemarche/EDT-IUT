# Satellys Pro

Application web mobile pour l'emploi du temps, les absences et les notes de l'IUT de La Rochelle.

## Architecture

```text
app/
  backend/proxy.py                 Proxy local Satellys/Calypso et serveur HTTP
  frontend/                        Frontend Alpine.js + PWA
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

Le proxy Python doit rester en fonctionnement pour les notes et Izly. Le Pack
GitHub Education donne accès à Azure for Students sous forme de crédits, pas à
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

Les sessions Izly en mémoire expirent lors du redémarrage du service ;
reconnecte Izly après une mise à jour.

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

## Izly

Depuis **Profil → Izly**, Satellys peut se connecter au compte Izly, afficher le
solde et synchroniser les opérations automatiquement toutes les cinq minutes
pendant que l’application est ouverte. La première connexion demande de coller
le lien d’activation envoyé par Izly. L’identifiant et le mot de passe sont
transmis au proxy Python qui tourne sur le PC, puis directement au service Izly.
Le proxy garde les données de session et le mot de passe en mémoire uniquement
pour renouveler la session ; ils expirent au bout de huit heures ou à l’arrêt du
proxy. Le navigateur mémorise les identifiants Satellys/Calypso dans son
stockage local pour reconnecter automatiquement l’application ; **Déconnexion**
les efface. Il conserve aussi un identifiant de session Izly pendant huit
heures maximum. Les routes Izly de Satellys
refusent les connexions hors réseau privé/local. La synchronisation Izly ne
fonctionne donc pas via VS Code Port Forwarding. Sur le Wi-Fi local, le code
secret transite en HTTP vers le proxy de ton PC ; cette liaison n’est pas
chiffrée par la configuration actuelle. Les notes restent en mémoire dans
l’interface pendant la session et ne se rechargent qu’à la demande ; le bouton
d’actualisation force une nouvelle récupération. Le proxy garde sa copie cinq
minutes pour accélérer les demandes répétées.

Les appels de synchronisation utilisent des endpoints SOAP/REST non documentés
et peuvent cesser de fonctionner si Izly les modifie. Ils sont indépendants de
l’API publique Logica2 réservée aux logiciels CROUS/marchands. L’import local
d’un relevé PDF reste disponible en complément. L’affichage du QR est masqué
pour le moment.

### Analyse de Zeru et licence

Le client local s’appuie sur le flux technique de [Zeru](https://github.com/yannouuuu/Zeru),
un client iOS non officiel. Cette adaptation du protocole est distribuée sous
GPL-3.0 ; le texte de la licence est conservé dans
[references/LICENSE-Zeru-GPL-3.0.txt](references/LICENSE-Zeru-GPL-3.0.txt).
Satellys reste un projet personnel ; toute redistribution de cette adaptation
doit respecter la GPL-3.0 et ses obligations sur le code source correspondant.

### API Izly documentée

L’inventaire des 39 opérations du Swagger Logica2 est dans
[references/izly_api_audit.md](references/izly_api_audit.md). Ce Swagger décrit
des routes marchandes avec clé API, tandis que la synchronisation étudiante
locale s’appuie sur les appels non documentés utilisés par Zeru.
