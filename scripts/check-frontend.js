const fs = require('fs');
const path = require('path');

const frontend = path.join(__dirname, '..', 'app', 'frontend');
const required = [
  'edt_final_satellys_semaine_42.html',
  'index.html',
  'app.css',
  'app.js',
  'manifest.json',
  'sw.js',
  'icons/icon-192.svg',
  'icons/icon-512.svg'
];

for (const relativePath of required) {
  const absolutePath = path.join(frontend, relativePath);
  if (!fs.existsSync(absolutePath)) {
    throw new Error(`Ressource frontend manquante : ${relativePath}`);
  }
}

const html = fs.readFileSync(
  path.join(frontend, 'index.html'),
  'utf8'
);
const appJs = fs.readFileSync(path.join(frontend, 'app.js'), 'utf8');
const appSource = `${html}\n${appJs}`;
for (const marker of ['manifest.json', 'sw.js', '/api/health', '/api/notes', '/api/absences', '/api/homework', 'Mes notes', 'Matières sans UE indiquée', 'Mes devoirs', 'Ajouter un devoir']) {
  if (!appSource.includes(marker)) {
    throw new Error(`Référence frontend manquante : ${marker}`);
  }
}

const legacy = fs.readFileSync(path.join(frontend, 'edt_final_satellys_semaine_42.html'), 'utf8');
if (!legacy.includes('index.html')) throw new Error('Ancienne URL frontend non redirigée.');

console.log('Frontend PWA: ok');
