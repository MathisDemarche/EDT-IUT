window.SatellysFeatures = window.SatellysFeatures || {};
window.SatellysFeatures.theme = {
    appliquerTheme(mode, persist = true) {
        this.themeMode = mode === 'light' ? 'light' : 'dark';
        document.documentElement.classList.toggle('theme-light', this.themeMode === 'light');
        document.documentElement.classList.toggle('dark', this.themeMode === 'dark');
        document.documentElement.classList.toggle('theme-dark', this.themeMode === 'dark');
        document.documentElement.style.colorScheme = this.themeMode;
        document.querySelector('meta[name="color-scheme"]')?.setAttribute('content', this.themeMode);
        const selectedAccent = this.accentColor === 'custom'
            ? this.customAccentColor
            : (this.couleursAccent.find(item => item.id === this.accentColor) || this.couleursAccent[0]).value;
        this.appliquerTeinte(selectedAccent);
        if (persist) localStorage.setItem('satellys.theme', this.themeMode);
    },

    appliquerAffichage(mode, persist = true) {
        this.displayMode = ['auto', 'mobile', 'desktop'].includes(mode) ? mode : 'auto';
        document.documentElement.dataset.displayMode = this.displayMode;
        if (persist) localStorage.setItem('satellys.display.mode', this.displayMode);
    },

    appliquerCouleur(colorId, persist = true) {
        if (colorId === 'custom') {
            this.appliquerCouleurPersonnalisee(this.customAccentColor);
            return;
        }
        const color = this.couleursAccent.find(item => item.id === colorId) || this.couleursAccent[0];
        this.accentColor = color.id;
        this.appliquerTeinte(color.value);
        if (persist) localStorage.setItem('satellys.accent', color.id);
    },

    appliquerCouleurPersonnalisee(value) {
        if (!/^#[0-9a-f]{6}$/i.test(value)) return;
        this.customAccentColor = value;
        this.accentColor = 'custom';
        this.appliquerTeinte(value);
        localStorage.setItem('satellys.accent', 'custom');
        localStorage.setItem('satellys.accentCustom', value);
    },

    melangerCouleurs(hex, autreHex, partAutre) {
        const parse = color => String(color).replace('#', '').match(/.{2}/g).map(channel => parseInt(channel, 16));
        const first = parse(hex);
        const second = parse(autreHex);
        const channels = first.map((channel, index) => Math.round(channel * (1 - partAutre) + second[index] * partAutre));
        return `#${channels.map(channel => channel.toString(16).padStart(2, '0')).join('')}`;
    },

    contrasteHex(firstHex, secondHex) {
        const luminance = hex => {
            const channels = String(hex).slice(1).match(/.{2}/g).map(channel => parseInt(channel, 16) / 255);
            const linear = channels.map(channel => channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4);
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
        };
        const first = luminance(firstHex);
        const second = luminance(secondHex);
        return (Math.max(first, second) + 0.05) / (Math.min(first, second) + 0.05);
    },

    appliquerTeinte(value) {
        const root = document.documentElement;
        const textBackground = this.themeMode === 'light' ? '#ffffff' : '#131d28';
        const textTarget = this.themeMode === 'light' ? '#172a3d' : '#ffffff';
        let accentText = value;
        for (let attempt = 0; attempt < 24 && this.contrasteHex(accentText, textBackground) < 4.5; attempt++) {
            accentText = this.melangerCouleurs(accentText, textTarget, 0.1);
        }
        const base = this.melangerCouleurs(value, '#101216', 0.48);
        root.style.setProperty('--satellys-accent', value);
        root.style.setProperty('--satellys-accent-text', accentText);
        root.style.setProperty('--satellys-accent-soft', `${value}20`);
        root.style.setProperty('--satellys-accent-dark', base);
        root.style.setProperty('--satellys-accent-contrast', this.contrasteHex(value, '#ffffff') >= 4.5 ? '#ffffff' : '#101216');
        root.style.setProperty('--satellys-header-gradient', `linear-gradient(135deg, ${this.melangerCouleurs(value, '#101216', 0.34)}, ${base}, ${this.melangerCouleurs(value, '#101216', 0.58)})`);
        document.querySelector('meta[name="theme-color"]')?.setAttribute('content', base);
        const launch = document.getElementById('launch-screen');
        if (launch) launch.style.background = 'var(--app-bg)';
    },

    accentGradient() {
        return 'var(--satellys-header-gradient, linear-gradient(135deg, #164e63, #0f766e, #111827))';
    },
};
