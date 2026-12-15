const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const alpineRoot = path.join(root, 'node_modules', 'alpinejs');
const vendorDirectory = path.join(root, 'app', 'frontend', 'vendor');
fs.mkdirSync(vendorDirectory, { recursive: true });
fs.copyFileSync(path.join(alpineRoot, 'dist', 'cdn.min.js'), path.join(vendorDirectory, 'alpine.min.js'));
const alpineLicense = ['LICENSE', 'LICENSE.md'].map(name => path.join(alpineRoot, name)).find(fs.existsSync);
if (alpineLicense) fs.copyFileSync(alpineLicense, path.join(vendorDirectory, 'LICENSE-alpinejs.txt'));
fs.copyFileSync(
  path.join(root, 'node_modules', 'tailwindcss', 'LICENSE'),
  path.join(vendorDirectory, 'LICENSE-tailwindcss.txt')
);
