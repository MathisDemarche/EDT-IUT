const MATIERES_IUT = [
            { semestre: 'S1', type: 'Ressource', pn: 'R1.01', intitule: 'Initiation au développement', gpu: 'DEV1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.02', intitule: "Développement d'interfaces web", gpu: 'WEB1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.03', intitule: "Introduction à l'architecture des ordinateurs", gpu: 'ARCHI1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.04', intitule: "Introduction aux systèmes d'exploitation et à leur fonctionnement", gpu: 'SYS1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.05', intitule: 'Introduction aux bases de données et SQL', gpu: 'BD1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.06', intitule: 'Mathématiques discrètes', gpu: 'MD1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.07', intitule: 'Outils mathématiques fondamentaux', gpu: 'OMF1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.08', intitule: 'Introduction à la gestion de projet et des organisations', gpu: 'GPO1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.09', intitule: "Introduction à l'économie durable et numérique", gpu: 'ECO1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.10', intitule: 'Anglais', gpu: 'ANG1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.11', intitule: 'Bases de la communication', gpu: 'COM1' },
            { semestre: 'S1', type: 'Ressource', pn: 'R1.12', intitule: 'Projet personnel et professionnel', gpu: 'PPP1' },
            { semestre: 'S1', type: 'SAÉ', pn: 'SAÉ 1.01', intitule: "Implémentation d'un besoin client", gpu: 'SAE1.1' },
            { semestre: 'S1', type: 'SAÉ', pn: 'SAÉ 1.02', intitule: "Comparaison d'approches algorithmiques", gpu: 'SAE1.2' },
            { semestre: 'S1', type: 'SAÉ', pn: 'SAÉ 1.03', intitule: "Installation d'un poste pour le développement", gpu: 'SAE1.3' },
            { semestre: 'S1', type: 'SAÉ', pn: 'SAÉ 1.04', intitule: "Création d'une base de données", gpu: 'SAE1.4' },
            { semestre: 'S1', type: 'SAÉ', pn: 'SAÉ 1.056', intitule: "Recueil de besoins, lancement d'un nouveau produit", gpu: 'SAE1.5' },
            { semestre: 'S1', type: 'Portfolio', pn: 'PORTFOLIO', intitule: 'Démarche portfolio', gpu: 'Folio1' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.01', intitule: 'Développement orienté objets', gpu: 'DEV2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.02', intitule: "Développement d'applications avec IHM", gpu: 'IHM2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.03', intitule: 'Qualité de développement', gpu: 'QUAL2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.04', intitule: 'Communication et fonction bas niveau', gpu: 'ASE2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.05', intitule: 'Introduction aux services réseaux', gpu: 'RES2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.06', intitule: "Exploitation d'une base de données", gpu: 'BD2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.07', intitule: 'Graphes', gpu: 'GRAPH2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.08', intitule: 'Outils numériques pour les statistiques descriptives', gpu: 'STAT2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.09', intitule: 'Méthodes numériques', gpu: 'NUM2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.10', intitule: "Introduction à la gestion des systèmes d'information", gpu: 'GPO2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.11', intitule: 'Introduction au droit', gpu: 'DROIT2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.12', intitule: 'Anglais', gpu: 'ANG2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.13', intitule: 'Communication technique', gpu: 'COM2' },
            { semestre: 'S2', type: 'Ressource', pn: 'R2.14', intitule: 'Projet professionnel et personnel', gpu: 'PPP2' },
            { semestre: 'S2', type: 'SAÉ', pn: 'SAÉ 2.01256', intitule: "Développement d'une application", gpu: 'SAE2.1256' },
            { semestre: 'S2', type: 'SAÉ', pn: 'SAÉ 2.03', intitule: 'Installation de services réseau', gpu: 'SAE2.3' },
            { semestre: 'S2', type: 'SAÉ', pn: 'SAÉ 2.04', intitule: "Exploitation d'une base de données", gpu: 'SAE2.4' },
            { semestre: 'S2', type: 'Portfolio', pn: 'PORTFOLIO', intitule: 'Portefeuille de compétences acquises durant le semestre', gpu: 'Folio2' }
        ];

        function semaineIso(date) {
            const parts = new Intl.DateTimeFormat('en-CA', {
                timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit'
            }).formatToParts(date);
            const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
            const utcDate = new Date(Date.UTC(Number(values.year), Number(values.month) - 1, Number(values.day)));
            const weekday = utcDate.getUTCDay() || 7;
            utcDate.setUTCDate(utcDate.getUTCDate() + 4 - weekday);
            const yearStart = new Date(Date.UTC(utcDate.getUTCFullYear(), 0, 1));
            return Math.ceil((((utcDate - yearStart) / 86400000) + 1) / 7);
        }

        function anneeSemaineIso(date) {
            const parts = new Intl.DateTimeFormat('en-CA', {
                timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit'
            }).formatToParts(date);
            const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
            const utcDate = new Date(Date.UTC(Number(values.year), Number(values.month) - 1, Number(values.day)));
            utcDate.setUTCDate(utcDate.getUTCDate() + 4 - (utcDate.getUTCDay() || 7));
            return utcDate.getUTCFullYear();
        }

        function app() {
            return {
                isLoggedIn: false,
                appReady: false,
                startupMessage: 'Préparation de votre espace…',
                numEtudiant: '',
                password: '',
                loading: false,
                authError: '',
                semaine: semaineIso(new Date()),
                annee: anneeSemaineIso(new Date()),
                edtParSemaine: {},
                requeteEnCours: null,
                semaineDeChargement: null,
                debutGlissementX: null,
                messageChargement: '',
                absences: [],
                absencesLoading: false,
                absencesLoaded: false,
                absencesError: '',
                notesLoading: false,
                notesAuthRequired: false,
                notesAuthUrl: '',
                notesError: '',
                notesSemesters: [],
                notesCacheKey: '',
                calypsoUsername: '',
                calypsoPassword: '',
                calypsoSessionReady: false,
                notesReport: null,
                notesAuthenticated: false,
                apiBaseUrl: '',
                serveurDisponible: null,
                profileName: '',
                profilePhotoUrl: '',
                profileClass: '',
                offlineMode: false,
                edtChanges: (() => { try { const value = JSON.parse(localStorage.getItem('satellys.edt.changes') || '[]'); return Array.isArray(value) ? value : []; } catch { return []; } })(),
                themeMode: localStorage.getItem('satellys.theme') || 'dark',
                displayMode: localStorage.getItem('satellys.display.mode') || 'auto',
                accentColor: localStorage.getItem('satellys.accent') || 'cyan',
                customAccentColor: localStorage.getItem('satellys.accentCustom') || '#14b8a6',
                offlineSavedAt: '',
                notificationsPermission: typeof Notification === 'undefined' ? 'unsupported' : Notification.permission,
                couleursAccent: [
                    { id: 'cyan', label: 'Turquoise', value: '#14b8a6' },
                    { id: 'violet', label: 'Violet', value: '#8b5cf6' },
                    { id: 'red', label: 'Rouge', value: '#ef4444' },
                    { id: 'green', label: 'Vert', value: '#22c55e' },
                    { id: 'orange', label: 'Orange', value: '#f97316' }
                ],
                notesSelectedSemesterId: localStorage.getItem('satellys.notes.semester') || '',
                notesSearch: '',
                notesFilter: 'all',
                notesView: localStorage.getItem('satellys.notes.view') || 'ue',
                dayOptions: (() => { try { return { stats: true, changes: true, breaks: true, homework: true, ...(JSON.parse(localStorage.getItem('satellys.day.options') || '{}')) }; } catch { return { stats: true, changes: true, breaks: true, homework: true }; } })(),
                notesTargetSubjectCode: '',
                notesTargetAverage: '10',
                notesNextCoefficient: '1',
                devoirs: [],
                devoirsLoading: false,
                devoirsError: '',
                courseMarks: {},
                courseMarksLoading: false,
                courseMarksError: '',
                devoirModalOpen: false,
                devoirSaving: false,
                devoirFormError: '',
                devoirForm: { title: '', course: '', dueDate: '', notes: '' },
                
                activeTab: 'journee',
                activeDay: 'Lundi',
                joursMapping: {
                    'Lundi': { lettre: 'L', chiffre: '' },
                    'Mardi': { lettre: 'M', chiffre: '' },
                    'Mercredi': { lettre: 'M', chiffre: '' },
                    'Jeudi': { lettre: 'J', chiffre: '' },
                    'Vendredi': { lettre: 'V', chiffre: '' }
                },
                edt: {},

                async init() {
                    this.mettreAJourJours();
                    this.appliquerTheme(this.themeMode, false);
                    this.appliquerCouleur(this.accentColor, false);
                    this.appliquerAffichage(this.displayMode, false);
                    // Hydrate the saved timetable without activating offline mode. The server
                    // session below decides whether the cached profile can be shown.
                    this.restaurerHorsLigne(false);
                    this.appReady = true;
                    document.getElementById('launch-screen')?.remove();
                    document.querySelector('[x-show="!appReady"]')?.remove();
                    let networkUnavailable = !navigator.onLine;
                    try {
                        this.verifierServeur();
                        localStorage.removeItem('satellys.credentials');
                        localStorage.removeItem('calypso.credentials');
                        sessionStorage.removeItem('satellys.credentials');
                        sessionStorage.removeItem('calypso.credentials');
                        sessionStorage.removeItem('satellys.izly.session');
                        localStorage.removeItem('satellys.izly.session');
                        const sessionController = new AbortController();
                        const sessionTimeout = setTimeout(() => sessionController.abort(), 5000);
                        let response;
                        try { response = await fetch(this.apiUrl('/api/session'), { cache: 'no-store', signal: sessionController.signal }); }
                        finally { clearTimeout(sessionTimeout); }
                        if (!response.ok) throw new Error(`Session indisponible (HTTP ${response.status}).`);
                        {
                            const session = await response.json();
                            this.calypsoUsername = session.calypsoUsername || '';
                            this.calypsoSessionReady = session.hasCalypso === true;
                            this.mettreAJourProfilGpu(session.gpuProfile);
                            if (session.authenticated && session.numeroEtudiant) {
                                this.numEtudiant = session.numeroEtudiant;
                                this.password = '';
                                this.isLoggedIn = true;
                                this.offlineMode = false;
                                const cachedWeek = Boolean(this.edtParSemaine[this.cleSemaine()]);
                                if (cachedWeek) {
                                    this.edt = this.edtParSemaine[this.cleSemaine()];
                                    this.chargerEmploiDuTempsDynamique(this.semaine, true).catch(error => {
                                        console.warn('Actualisation EDT différée.', error);
                                        this.offlineMode = !navigator.onLine;
                                    });
                                } else {
                                    this.loading = true;
                                    this.startupMessage = 'Reconnexion sécurisée…';
                                    try { await this.chargerEmploiDuTempsDynamique(this.semaine, true); }
                                    catch (error) {
                                        this.offlineMode = !navigator.onLine;
                                        if (!navigator.onLine) { this.isLoggedIn = false; throw error; }
                                        console.warn('Emploi du temps temporairement indisponible.', error);
                                    }
                                    finally { this.loading = false; }
                                }
                                {
                                    const today = this.jourDansFuseau(new Date());
                                    if (this.edt[today]) this.activeDay = today;
                                    const next = this.semaineDecalee(1);
                                    this.prechargerSemaine(next.semaine, next.annee);
                                    this.chargerAbsences();
                                    this.chargerDevoirs();
                                    this.chargerMarquagesCours();
                                    if (this.calypsoSessionReady) this.chargerNotes();
                                }
                            }
                        }
                    } catch (error) {
                        console.warn('Initialisation locale impossible.', error);
                        networkUnavailable = !navigator.onLine;
                    }
                    if (!this.isLoggedIn && networkUnavailable) this.restaurerHorsLigne();
                    document.addEventListener('visibilitychange', () => {
                        if (document.visibilityState === 'visible') this.expirerDevoirs();
                    });
                    window.setInterval(() => this.verifierRappels(), 15 * 60 * 1000);
                    window.setInterval(() => this.expirerDevoirs(), 60 * 1000);
                    window.setInterval(() => {
                        if (document.visibilityState === 'visible' && navigator.onLine && this.isLoggedIn) {
                            if (this.offlineMode) this.reconnecterDepuisHorsLigne();
                            else this.synchroniserEdt();
                        }
                    }, 20 * 60 * 1000);
                    this.verifierRappels();
                    window.addEventListener('online', () => this.reconnecterDepuisHorsLigne());
                    this.appReady = true;
                    if (new URLSearchParams(window.location.search).get('action') === 'add-devoir' && this.isLoggedIn) {
                        this.ouvrirAjoutDevoir();
                    }
                    document.getElementById('launch-screen')?.remove();
                },

                async verifierServeur() {
                    const controller = new AbortController();
                    const timeout = setTimeout(() => controller.abort(), 4000);
                    try {
                        const response = await fetch(this.apiUrl('/api/health'), {
                            method: 'GET',
                            cache: 'no-store',
                            headers: { Accept: 'application/json' },
                            signal: controller.signal
                        });
                        if (!response.ok) throw new Error(`HTTP ${response.status}`);
                        const data = await response.json();
                        this.serveurDisponible = data.ok === true;
                        if (!this.serveurDisponible) throw new Error('Réponse proxy invalide');
                    } catch (error) {
                        this.serveurDisponible = false;
                        if (!this.isLoggedIn) this.startupMessage = 'Serveur local indisponible';
                        console.warn('Vérification du proxy impossible.', error);
                    } finally {
                        clearTimeout(timeout);
                    }
                },

                cleSemaine(semaine = this.semaine, annee = this.annee) {
                    return `${annee}-S${String(semaine).padStart(2, '0')}`;
                },

                semaineDecalee(delta) {
                    const lundi = new Date(Date.UTC(this.annee, 0, 4));
                    lundi.setUTCDate(lundi.getUTCDate() - ((lundi.getUTCDay() + 6) % 7) + (this.semaine - 1 + delta) * 7);
                    return { annee: anneeSemaineIso(lundi), semaine: semaineIso(lundi) };
                },

                sauverOptionsJour() { localStorage.setItem('satellys.day.options', JSON.stringify(this.dayOptions)); },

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

                notificationsDisponibles() {
                    return typeof Notification !== 'undefined' && 'serviceWorker' in navigator;
                },

                async activerNotifications() {
                    if (!this.notificationsDisponibles()) return;
                    try {
                        this.notificationsPermission = await Notification.requestPermission();
                        if (this.notificationsPermission === 'granted') {
                            this.afficherNotification('Notifications activées', 'Tu recevras les rappels locaux de Satellys.', 'satellys-notifications');
                            this.verifierRappels();
                        }
                    } catch (error) {
                        console.warn('Autorisation des notifications indisponible.', error);
                        this.notificationsPermission = Notification.permission;
                    }
                },

                async afficherNotification(title, body, tag, actions = []) {
                    if (this.notificationsPermission !== 'granted') return;
                    const options = { body, tag, renotify: false, icon: 'icons/icon-192.svg', badge: 'icons/icon-192.svg', actions };
                    try {
                        const registration = await navigator.serviceWorker.ready;
                        await registration.showNotification(title, options);
                    } catch {
                        try { new Notification(title, options); } catch {}
                    }
                },

                sauvegarderHorsLigne() {
                    if (!this.numEtudiant || !this.isLoggedIn) return;
                    const savedAt = new Date().toISOString();
                    const snapshot = {
                        version: 1,
                        savedAt,
                        numeroEtudiant: this.numEtudiant,
                        profileName: this.profileName,
                        profileClass: this.profileClass,
                        semaine: this.semaine,
                        annee: this.annee,
                        activeDay: this.activeDay,
                        edtParSemaine: this.edtParSemaine,
                        devoirs: this.devoirs.filter(item => !item.dueDate || item.dueDate >= this.dateISO()),
                        courseMarks: this.courseMarks,
                        edtChanges: this.edtChanges
                    };
                    try {
                        localStorage.setItem('satellys.offline.snapshot', JSON.stringify(snapshot));
                        this.offlineSavedAt = savedAt;
                    } catch (error) { console.warn('Sauvegarde hors ligne indisponible.', error); }
                },

                restaurerHorsLigne(activateOfflineSession = true) {
                    try {
                        const snapshot = JSON.parse(localStorage.getItem('satellys.offline.snapshot') || 'null');
                        if (!snapshot?.numeroEtudiant || !snapshot?.edtParSemaine) return false;
                        this.numEtudiant = snapshot.numeroEtudiant;
                        this.profileName = snapshot.profileName || '';
                        this.profileClass = snapshot.profileClass || '';
                        this.semaine = snapshot.semaine || this.semaine;
                        this.annee = snapshot.annee || this.annee;
                        this.activeDay = snapshot.activeDay || this.activeDay;
                        this.edtParSemaine = snapshot.edtParSemaine;
                        this.edt = this.edtParSemaine[this.cleSemaine()] || this.edtParSemaine[this.semaine] || {};
                        this.devoirs = Array.isArray(snapshot.devoirs) ? snapshot.devoirs : [];
                        this.devoirs = this.devoirs.filter(item => !item.dueDate || item.dueDate >= this.dateISO());
                        this.courseMarks = snapshot.courseMarks || {};
                        this.edtChanges = Array.isArray(snapshot.edtChanges) ? snapshot.edtChanges : [];
                        this.offlineSavedAt = snapshot.savedAt || '';
                        this.appliquerMarquagesCours();
                        this.mettreAJourJours();
                        if (activateOfflineSession) {
                            this.offlineMode = true;
                            this.isLoggedIn = true;
                            this.startupMessage = 'Consultation hors ligne';
                            this.authError = '';
                        }
                        return true;
                    } catch {
                        return false;
                    }
                },

                verifierRappels() {
                    if (this.notificationsPermission !== 'granted' || !this.isLoggedIn) return;
                    const now = new Date();
                    const today = this.dateISO(now);
                    const tomorrow = this.dateISOOffset(1);
                    const parisHour = Number(new Intl.DateTimeFormat('fr-FR', {
                        timeZone: 'Europe/Paris', hour: '2-digit', hourCycle: 'h23'
                    }).format(now));
                    const reminders = [
                        ...this.devoirs.filter(item => !item.completed && item.dueDate).map(item => ({
                            key: `homework-${item.id}-${item.dueDate}`,
                            date: item.dueDate,
                            title: 'Devoir à rendre', body: `${item.title}${item.course ? ` · ${item.course}` : ''}`
                        })),
                        ...this.prochainesEvaluations().map(item => ({
                            key: `assessment-${item.code_brut}-${item.date}`,
                            date: item.date,
                            title: this.libelleEvaluationCours(item), body: `${item.matiere} · ${this.formatDateEvaluation(item)} à ${item.heure}`
                        }))
                    ];
                    reminders.forEach(reminder => {
                        if (reminder.date !== today && reminder.date !== tomorrow) return;
                        if (reminder.date === today && (parisHour < 7 || parisHour >= 21)) return;
                        const cadence = reminder.date === today ? 'jour-j' : 'veille';
                        const key = `satellys.reminded.${reminder.key}.${cadence}`;
                        if (localStorage.getItem(key)) return;
                        localStorage.setItem(key, '1');
                        this.afficherNotification(
                            reminder.date === today ? `Aujourd’hui · ${reminder.title}` : `Demain · ${reminder.title}`,
                            reminder.body,
                            key,
                            [{ action: 'add-homework', title: 'Ajouter un devoir' }]
                        );
                    });
                },

                dateISO(date = new Date()) {
                    const parts = new Intl.DateTimeFormat('en-CA', {
                        timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit'
                    }).formatToParts(date);
                    const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
                    return `${values.year}-${values.month}-${values.day}`;
                },

                dateISOOffset(days) {
                    const [year, month, day] = this.dateISO().split('-').map(Number);
                    const date = new Date(Date.UTC(year, month - 1, day + days));
                    return date.toISOString().slice(0, 10);
                },

                dateDuJourComplete() {
                    return new Intl.DateTimeFormat('fr-FR', {
                        timeZone: 'Europe/Paris', weekday: 'long', day: 'numeric', month: 'long'
                    }).format(new Date());
                },

                prenomProfil() {
                    const words = String(this.profileName || '').trim().split(/\s+/);
                    return words.length > 1 ? words[words.length - 1] : (words[0] || '');
                },

                coursDuJour() {
                    const today = this.dateISO();
                    const name = new Intl.DateTimeFormat('fr-FR', { timeZone: 'Europe/Paris', weekday: 'long' })
                        .format(new Date()).replace(/^./, letter => letter.toLocaleUpperCase('fr-FR'));
                    const current = Object.values(this.edtParSemaine).flatMap(week => Object.values(week || {}).flat());
                    return current.filter(course => course.date === today || (!course.date && name === this.activeDay));
                },

                devoirsDuJour() {
                    const today = this.dateISO();
                    const tomorrow = this.dateISOOffset(1);
                    return this.devoirs.filter(item => !item.completed && item.dueDate && item.dueDate >= today && item.dueDate <= tomorrow)
                        .sort((a, b) => a.dueDate.localeCompare(b.dueDate));
                },

                expirerDevoirs() {
                    const active = this.devoirs.filter(item => !item.dueDate || item.dueDate >= this.dateISO());
                    if (active.length === this.devoirs.length) return;
                    this.devoirs = active;
                    this.sauvegarderHorsLigne();
                    if (navigator.onLine && this.isLoggedIn && !this.offlineMode) this.chargerDevoirs();
                },

                evaluationsDuJour() {
                    return this.coursDuJour().filter(course => this.estEvaluationCours(course));
                },

                heureDebutCours(course) { return String(course?.heure || '').split(/\s*[-–]\s*/)[0] || ''; },
                heureFinCours(course) { return String(course?.heure || '').split(/\s*[-–]\s*/)[1] || ''; },
                statutCours(course) {
                    const now = new Date();
                    const hm = value => { const [h, m] = String(value || '').split(':').map(Number); return h * 60 + (m || 0); };
                    const range = String(course?.heure || '').match(/(\d{1,2}:\d{2})\s*[-–]\s*(\d{1,2}:\d{2})/);
                    if (!range) return 'à venir';
                    const current = now.getHours() * 60 + now.getMinutes();
                    return current >= hm(range[1]) && current < hm(range[2]) ? 'en cours' : current >= hm(range[2]) ? 'terminé' : 'à venir';
                },
                pauseEntre(previous, next) {
                    const end = String(previous?.heure || '').match(/[-–]\s*(\d{1,2}:\d{2})/);
                    const start = String(next?.heure || '').match(/(\d{1,2}:\d{2})/);
                    if (!end || !start) return '';
                    const mins = value => { const [h, m] = value.split(':').map(Number); return h * 60 + m; };
                    const gap = mins(start[1]) - mins(end[1]);
                    return gap >= 20 ? `Pause de ${Math.floor(gap / 60) ? `${Math.floor(gap / 60)} h ` : ''}${gap % 60 ? `${gap % 60} min` : ''}` : '';
                },
                resumeChronologie() {
                    const courses = this.coursDuJour();
                    const current = courses.find(c => this.statutCours(c) === 'en cours');
                    const next = courses.find(c => this.statutCours(c) === 'à venir');
                    if (current) return `En cours : ${current.matiere}`;
                    if (next) return `Prochain cours à ${this.heureDebutCours(next)} · ${next.matiere}`;
                    return courses.length ? 'Tous les cours sont terminés' : 'Aucun cours prévu aujourd’hui';
                },
                prochainCoursResume() { return this.offlineMode ? 'Aucun cours aujourd’hui dans les données synchronisées.' : 'Aucun cours prévu aujourd’hui. Ta prochaine journée de cours est dans l’EDT.'; },

                resumeJournee() {
                    const classes = this.coursDuJour().length;
                    const tasks = this.devoirsDuJour().length;
                    if (this.offlineMode) return `Dernière synchro ${this.offlineSavedAt ? new Date(this.offlineSavedAt).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : 'inconnue'} · hors ligne`;
                    if (!classes && !tasks) return 'Rien d’urgent prévu. Profite de ta journée.';
                    const pieces = [];
                    if (classes) pieces.push(`${classes} ${classes === 1 ? 'cours' : 'cours'}`);
                    if (tasks) pieces.push(`${tasks} échéance${tasks > 1 ? 's' : ''} aujourd’hui ou demain`);
                    return pieces.join(' · ');
                },

                ouvrirVueCoursJour() {
                    const now = new Date();
                    this.semaine = semaineIso(now);
                    this.annee = anneeSemaineIso(now);
                    this.mettreAJourJours();
                    this.activeDay = this.jourDansFuseau(now) || 'Lundi';
                    this.activeTab = 'cours';
                    const key = this.cleSemaine();
                    if (!this.edtParSemaine[key] && navigator.onLine) this.chargerEmploiDuTempsDynamique(this.semaine);
                    else this.edt = this.edtParSemaine[key] || this.edtParSemaine[this.semaine] || {};
                },

                detecterChangementsEdt(week, schedule, year = this.annee) {
                    const key = `satellys.edt.snapshot.${year}.${week}`;
                    const today = this.dateISO();
                    const current = Object.values(schedule || {}).flat().map(course => ({
                        key: String(course.code_brut || ''),
                        subject: String(course.matiere || ''),
                        date: String(course.date || ''),
                        hour: String(course.heure || ''),
                        room: String(course.salle || ''),
                        teacher: String(course.prof || '')
                    }));
                    let previous;
                    try { previous = JSON.parse(localStorage.getItem(key) || 'null'); } catch { previous = null; }
                    const changes = [];
                    if (previous?.student === this.numEtudiant && Array.isArray(previous.items) && current.length) {
                        const oldByKey = new Map(previous.items.map(item => [item.key, item]));
                        const newByKey = new Map(current.map(item => [item.key, item]));
                        const matchedOld = new Set();
                        const matchedNew = new Set();
                        for (const [id, oldItem] of oldByKey) {
                            const fresh = newByKey.get(id);
                            if (!fresh) continue;
                            matchedOld.add(id); matchedNew.add(id);
                            const course = fresh.subject || oldItem.subject || 'Cours';
                            if (fresh.room !== oldItem.room) changes.push({
                                key: `${id}-room-${fresh.room}`, title: `${course} · salle modifiée`,
                                detail: `${oldItem.room || 'Salle inconnue'} → ${fresh.room || 'Salle inconnue'}`
                            });
                            if (fresh.hour !== oldItem.hour || fresh.date !== oldItem.date) changes.push({
                                key: `${id}-time-${fresh.date}-${fresh.hour}`, title: `${course} · horaire modifié`,
                                detail: `${oldItem.date} ${oldItem.hour} → ${fresh.date} ${fresh.hour}`
                            });
                            if (fresh.teacher !== oldItem.teacher) changes.push({
                                key: `${id}-teacher-${fresh.teacher}`, title: `${course} · enseignant modifié`,
                                detail: `${oldItem.teacher || 'Non renseigné'} → ${fresh.teacher || 'Non renseigné'}`
                            });
                        }
                        const unmatchedOld = previous.items.filter(item => !matchedOld.has(item.key) && item.date >= today);
                        const unmatchedNew = current.filter(item => !matchedNew.has(item.key));
                        for (const oldItem of unmatchedOld) {
                            const movedIndex = unmatchedNew.findIndex(fresh => fresh.subject === oldItem.subject && fresh.teacher === oldItem.teacher);
                            if (movedIndex >= 0) {
                                const fresh = unmatchedNew.splice(movedIndex, 1)[0];
                                changes.push({ key: `${fresh.key}-moved-${fresh.date}-${fresh.hour}`, title: `${fresh.subject} · cours déplacé`, detail: `${oldItem.date} ${oldItem.hour} → ${fresh.date} ${fresh.hour}` });
                            } else {
                                changes.push({ key: `${oldItem.key}-removed`, title: `${oldItem.subject || 'Cours'} · annulation probable`, detail: `Le cours du ${oldItem.date} à ${oldItem.hour} n’apparaît plus dans GPU.` });
                            }
                        }
                        unmatchedNew.forEach(fresh => changes.push({ key: `${fresh.key}-added`, title: `${fresh.subject || 'Cours'} · ajouté`, detail: `${fresh.date} · ${fresh.hour} · ${fresh.room || 'Salle inconnue'}` }));
                    }
                    try { localStorage.setItem(key, JSON.stringify({ student: this.numEtudiant, items: current })); } catch {}
                    if (!changes.length) return;
                    const known = new Set(this.edtChanges.map(item => item.key));
                    const novel = changes.filter(change => !known.has(change.key));
                    if (!novel.length) return;
                    this.edtChanges = [...novel, ...this.edtChanges].slice(0, 20);
                    localStorage.setItem('satellys.edt.changes', JSON.stringify(this.edtChanges));
                    this.edtChanges.slice(0, novel.length).forEach(change => {
                        this.afficherNotification(change.title, change.detail, `edt-${change.key}`);
                    });
                },

                effacerChangementsEdt() {
                    this.edtChanges = [];
                    localStorage.removeItem('satellys.edt.changes');
                    this.sauvegarderHorsLigne();
                },

                async synchroniserEdt() {
                    if (!navigator.onLine || this.loading || !this.isLoggedIn) return;
                    try {
                        await this.chargerEmploiDuTempsDynamique(this.semaine, true);
                        this.offlineMode = false;
                        this.sauvegarderHorsLigne();
                        this.verifierRappels();
                    } catch (error) {
                        console.warn('Actualisation EDT impossible ; affichage de la dernière copie.', error);
                        this.offlineMode = !navigator.onLine;
                        if (!navigator.onLine) this.restaurerHorsLigne();
                    }
                },

                async reconnecterDepuisHorsLigne() {
                    if (!this.offlineMode) return;
                    try {
                        const response = await fetch(this.apiUrl('/api/session'), { cache: 'no-store' });
                        if (!response.ok) return;
                        const session = await response.json();
                        if (!session.authenticated) {
                            this.authError = 'Ta session a expiré. Reconnecte-toi pour synchroniser tes données.';
                            this.offlineMode = false;
                            this.isLoggedIn = false;
                            return;
                        }
                        this.offlineMode = false;
                        this.isLoggedIn = true;
                        this.mettreAJourProfilGpu(session.gpuProfile);
                        await Promise.all([
                            this.chargerEmploiDuTempsDynamique(this.semaine, true),
                            this.chargerDevoirs(),
                            this.chargerMarquagesCours()
                        ]);
                        this.sauvegarderHorsLigne();
                        this.verifierRappels();
                    } catch {
                        this.offlineMode = !navigator.onLine;
                    }
                },

                quitterModeHorsLigne() {
                    this.authError = 'Reconnecte-toi pour synchroniser tes données.';
                    this.offlineMode = false;
                    this.isLoggedIn = false;
                },

                async chargerNotes(forceRefresh = false) {
                    if (!this.isLoggedIn || this.notesLoading) return;
                    if (!this.calypsoUsername || (!this.calypsoPassword && !this.calypsoSessionReady)) {
                        this.notesAuthRequired = true;
                        this.notesError = '';
                        return;
                    }
                    const cacheKey = `${this.numEtudiant.trim()}\n${this.calypsoUsername.trim()}\n${this.calypsoPassword}\n${this.notesSelectedSemesterId}`;
                    if (!forceRefresh && this.notesAuthenticated && this.notesCacheKey === cacheKey) return;
                    this.notesLoading = true;
                    this.notesError = '';
                    let notesTimeout;
                    try {
                        const controller = new AbortController();
                        notesTimeout = setTimeout(() => controller.abort(), 20000);
                        const response = await fetch(this.apiUrl('/api/notes'), {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                numeroEtudiant: this.numEtudiant.trim(),
                                password: this.password,
                                calypsoUsername: this.calypsoUsername,
                                calypsoPassword: this.calypsoPassword,
                                semesterId: this.notesSelectedSemesterId,
                                forceRefresh
                            }),
                            signal: controller.signal
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.error || 'Impossible de contacter Calypso.');
                        this.notesAuthRequired = !data.authenticated;
                        this.notesAuthenticated = Boolean(data.authenticated);
                        this.notesError = data.authenticated ? '' : (data.message || '');
                        this.notesAuthUrl = data.auth_url || '';
                        this.notesSemesters = data.semesters || [];
                        this.notesSelectedSemesterId = String(data.selected_semester_id || this.notesSelectedSemesterId || '');
                        if (this.notesSelectedSemesterId) localStorage.setItem('satellys.notes.semester', this.notesSelectedSemesterId);
                        this.notesReport = data.report || null;
                        this.profileName = data.report?.student_name || this.profileName;
                        this.profilePhotoUrl = data.report?.student_avatar || data.report?.student_photo_url || this.profilePhotoUrl;
                        if (data.authenticated) {
                            this.calypsoSessionReady = true;
                            this.notesCacheKey = `${this.numEtudiant.trim()}\n${this.calypsoUsername.trim()}\n${this.calypsoPassword}\n${this.notesSelectedSemesterId}`;
                        } else {
                            this.notesCacheKey = '';
                        }
                    } catch (error) {
                        this.notesError = error.name === 'AbortError'
                            ? 'Le chargement des notes a dépassé 20 secondes. Réessaie.'
                            : error instanceof Error ? error.message : 'Impossible de charger les notes.';
                    } finally {
                        clearTimeout(notesTimeout);
                        this.notesLoading = false;
                    }
                },

                formatNote(value) {
                    if (value === null || value === undefined || value === '' || value === '~') return '—';
                    const text = String(value);
                    return Number.isFinite(Number(text.replace(',', '.'))) ? `${text.replace('.', ',')}/20` : text;
                },

                libelleProgression(status) {
                    if (status === 'met') return 'Seuils respectés (indicatif)';
                    if (status === 'not_met') return 'Limite de compensation dépassée';
                    if (status === 'pending') return 'À confirmer · notes manquantes';
                    return 'Non disponible';
                },

                notesFailedUes() {
                    return Array.isArray(this.notesReport?.failed_ues) ? this.notesReport.failed_ues : [];
                },

                notesBelow8Ues() {
                    return Array.isArray(this.notesReport?.below_8_ues) ? this.notesReport.below_8_ues : [];
                },

                notesCompensableUes() {
                    return Array.isArray(this.notesReport?.compensable_ues) ? this.notesReport.compensable_ues : [];
                },

                notesMissingUes() {
                    return Array.isArray(this.notesReport?.missing_ues) ? this.notesReport.missing_ues : [];
                },

                async changerSemestreNotes() {
                    this.notesCacheKey = '';
                    this.notesTargetSubjectCode = '';
                    await this.chargerNotes(true);
                },

                libelleSemestreNotes(semester, index) {
                    const title = semester?.titre || semester?.titre_num || semester?.annee_scolaire || '';
                    const number = semester?.semestre_id ? `S${semester.semestre_id}` : `Semestre ${index + 1}`;
                    return title ? `${number} · ${title}` : number;
                },

                notesSubjectsFiltered() {
                    const query = this.notesSearch.trim().toLocaleLowerCase('fr');
                    return (Array.isArray(this.notesReport?.subjects) ? this.notesReport.subjects : []).filter(subject => {
                        const average = subject.average == null ? null : Number(String(subject.average).replace(',', '.'));
                        if (this.notesFilter === 'below10' && !(average !== null && Number.isFinite(average) && average < 10)) return false;
                        if (this.notesFilter === 'missing' && average !== null && Number.isFinite(average)) return false;
                        if (!query) return true;
                        return `${subject.code || ''} ${subject.title || ''} ${subject.category || ''} ${subject.ue_codes?.join(' ') || subject.ue_code || ''}`.toLocaleLowerCase('fr').includes(query);
                    });
                },

                notesUesFiltered() {
                    const query = this.notesSearch.trim().toLocaleLowerCase('fr');
                    const filtered = this.notesSubjectsFiltered();
                    const allSubjects = Array.isArray(this.notesReport?.subjects) ? this.notesReport.subjects : [];
                    return (Array.isArray(this.notesReport?.ues) ? this.notesReport.ues : []).map(ue => {
                        const ueMatches = query && `${ue.code || ''} ${ue.title || ''}`.toLocaleLowerCase('fr').includes(query);
                        const subjects = filtered.filter(subject => (subject.ue_codes || []).includes(ue.code));
                        return { ...ue, subjects: ueMatches && this.notesFilter === 'all' ? allSubjects.filter(subject => (subject.ue_codes || []).includes(ue.code)) : subjects, ueMatches };
                    }).filter(ue => ue.subjects.length || ue.ueMatches || (!query && this.notesFilter === 'all'));
                },

                notesUnassignedSubjects() {
                    return this.notesSubjectsFiltered().filter(subject => !(subject.ue_codes || []).length);
                },

                toggleNotesAccordions(open) {
                    document.querySelectorAll('[data-note-accordion]').forEach(item => { item.open = open; });
                },

                notesTargetResult() {
                    const subject = (this.notesReport?.subjects || []).find(item => item.code === this.notesTargetSubjectCode);
                    if (!subject) return 'Choisis une matière pour afficher le calcul.';
                    const target = Number(String(this.notesTargetAverage).replace(',', '.'));
                    const nextCoefficient = Number(String(this.notesNextCoefficient).replace(',', '.'));
                    const currentCoefficient = Number(subject.graded_coefficient || 0);
                    const weightedPoints = Number(subject.weighted_points || 0);
                    if (!Number.isFinite(target) || target < 0 || target > 20 || !Number.isFinite(nextCoefficient) || nextCoefficient <= 0) return 'Saisis un objectif de 0 à 20 et un coefficient positif.';
                    if (currentCoefficient <= 0) return 'Il faut une note publiée avec un coefficient pour calculer un objectif.';
                    const required = (target * (currentCoefficient + nextCoefficient) - weightedPoints) / nextCoefficient;
                    if (required <= 0) return `Objectif déjà atteint avec les notes connues (moyenne estimée ${this.formatNote(subject.estimated_average)}).`;
                    if (required > 20) return `Il faudrait ${required.toFixed(2).replace('.', ',')}/20 : cet objectif n'est pas atteignable avec une seule note.`;
                    return `Il te faudrait environ ${required.toFixed(2).replace('.', ',')}/20 à la prochaine évaluation.`;
                },

                mettreAJourJours() {
                    const janvierQuatre = new Date(Date.UTC(this.annee, 0, 4));
                    const lundi = new Date(janvierQuatre);
                    lundi.setUTCDate(janvierQuatre.getUTCDate() + (this.semaine - 1) * 7 - 6);
                    Object.keys(this.joursMapping).forEach((jour, index) => {
                        const date = new Date(lundi);
                        date.setUTCDate(lundi.getUTCDate() + index);
                        this.joursMapping[jour].chiffre = String(date.getUTCDate());
                    });
                },

                async connecter() {
                    if (!this.numEtudiant.trim() || !this.password.trim()) {
                        this.authError = 'Veuillez saisir un numéro étudiant et un mot de passe.';
                        return;
                    }
                    this.loading = true;
                    this.authError = '';

                    try {
                        await this.chargerEmploiDuTempsDynamique();
                        this.isLoggedIn = true;
                        this.offlineMode = false;
                        this.activeTab = 'journee';
                        if (this.calypsoUsername && this.calypsoPassword) {
                            this.chargerNotes();
                        }
                        
                        const todayStr = this.jourDansFuseau(new Date());
                        if (this.edt[todayStr]) this.activeDay = todayStr;
                        const next = this.semaineDecalee(1);
                        this.prechargerSemaine(next.semaine, next.annee);
                        this.chargerAbsences();
                        this.chargerDevoirs();
                        this.chargerMarquagesCours();
                        this.sauvegarderHorsLigne();
                    } catch (error) {
                        console.error('Impossible de charger l\'emploi du temps.', error);
                        this.isLoggedIn = false;
                        this.authError = error instanceof Error
                            ? error.message
                            : 'Connexion ou téléchargement impossible. Vérifiez le proxy et vos identifiants.';
                    } finally {
                        this.loading = false;
                    }
                },

                async changerSemaine(delta) {
                    const prochaine = this.semaineDecalee(delta);
                    this.semaine = prochaine.semaine;
                    this.annee = prochaine.annee;
                    this.mettreAJourJours();
                    this.activeDay = 'Lundi';
                    this.edt = this.edtParSemaine[this.cleSemaine()] || {};
                    await this.chargerSemaine();
                },

                async chargerSemaine() {
                    if (!this.isLoggedIn) return;
                    const key = this.cleSemaine();
                    if (this.edtParSemaine[key]) {
                        this.edt = this.edtParSemaine[key];
                        this.activeDay = 'Lundi';
                        this.mettreAJourJours();
                        const next = this.semaineDecalee(1);
                        this.prechargerSemaine(next.semaine, next.annee);
                        return;
                    }
                    this.mettreAJourJours();
                    this.loading = true;
                    this.semaineDeChargement = this.semaine;
                    this.messageChargement = `Chargement de la semaine ${this.semaine}...`;
                    this.authError = '';
                    try {
                        await this.chargerEmploiDuTempsDynamique();
                        this.activeDay = 'Lundi';
                        const next = this.semaineDecalee(1);
                        this.prechargerSemaine(next.semaine, next.annee);
                    } catch (error) {
                        if (error.name === 'AbortError') return;
                        console.error('Impossible de changer de semaine.', error);
                        this.authError = error instanceof Error
                            ? error.message
                            : 'Impossible de charger cette semaine.';
                    } finally {
                        this.loading = false;
                        this.semaineDeChargement = null;
                        this.messageChargement = '';
                    }
                },

                deconnecter() {
                    if (this.requeteEnCours) this.requeteEnCours.abort();
                    fetch(this.apiUrl('/api/session/logout'), {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: '{}',
                        keepalive: true
                    }).catch(() => {});
                    this.isLoggedIn = false;
                    this.calypsoSessionReady = false;
                    this.password = '';
                    this.calypsoPassword = '';
                    this.profileName = '';
                    this.profilePhotoUrl = '';
                    this.profileClass = '';
                    this.notesReport = null;
                    this.notesSemesters = [];
                    this.notesAuthenticated = false;
                    this.notesCacheKey = '';
                    this.devoirs = [];
                    this.devoirsError = '';
                    this.courseMarks = {};
                    sessionStorage.removeItem('satellys.credentials');
                    sessionStorage.removeItem('calypso.credentials');
                    localStorage.removeItem('satellys.credentials');
                    localStorage.removeItem('calypso.credentials');
                },

                async chargerDevoirs() {
                    if (!this.isLoggedIn || this.devoirsLoading || this.offlineMode || !navigator.onLine) return;
                    this.devoirsLoading = true;
                    this.devoirsError = '';
                    try {
                        const response = await fetch(this.apiUrl('/api/homework'), {
                            cache: 'no-store',
                            headers: { Accept: 'application/json' }
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.error || 'Impossible de charger les devoirs.');
                        if (!Array.isArray(data.items)) throw new Error('Réponse devoirs invalide.');
                        this.devoirs = data.items;
                        this.sauvegarderHorsLigne();
                        this.verifierRappels();
                    } catch (error) {
                        this.devoirsError = error instanceof Error ? error.message : 'Impossible de charger les devoirs.';
                    } finally {
                        this.devoirsLoading = false;
                    }
                },

                async chargerMarquagesCours() {
                    if (!this.isLoggedIn || this.courseMarksLoading || this.offlineMode || !navigator.onLine) return;
                    this.courseMarksLoading = true;
                    try {
                        const response = await fetch(this.apiUrl('/api/course-marks'), {
                            cache: 'no-store',
                            headers: { Accept: 'application/json' }
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.error || 'Impossible de charger les évaluations confirmées.');
                        this.courseMarks = Object.fromEntries(
                            (Array.isArray(data.items) ? data.items : [])
                                .filter(mark => mark?.courseKey && mark.isDs === true)
                                .map(mark => [mark.courseKey, true])
                        );
                        this.appliquerMarquagesCours();
                        this.sauvegarderHorsLigne();
                    } catch (error) {
                        this.courseMarksError = error instanceof Error ? error.message : 'Impossible de charger les évaluations confirmées.';
                    } finally {
                        this.courseMarksLoading = false;
                    }
                },

                appliquerMarquagesCours() {
                    Object.values(this.edtParSemaine).forEach(semaine => {
                        Object.values(semaine || {}).flat().forEach(cours => {
                            cours.manualDs = this.courseMarks[cours.code_brut] === true;
                        });
                    });
                },

                async basculerDsCours(cours) {
                    if (this.offlineMode || !navigator.onLine) return;
                    const isDs = !cours.manualDs;
                    try {
                        const response = await fetch(this.apiUrl('/api/course-marks'), {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
                            body: JSON.stringify({ courseKey: cours.code_brut, isDs })
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.error || 'Impossible d’enregistrer le DS.');
                        this.courseMarks = Object.fromEntries(
                            (Array.isArray(data.items) ? data.items : [])
                                .filter(mark => mark?.courseKey && mark.isDs === true)
                                .map(mark => [mark.courseKey, true])
                        );
                        this.appliquerMarquagesCours();
                        this.sauvegarderHorsLigne();
                    } catch (error) {
                        this.courseMarksError = error instanceof Error ? error.message : 'Impossible d’enregistrer le DS.';
                    }
                },

                ouvrirAjoutDevoir() {
                    if (this.offlineMode || !navigator.onLine) return;
                    this.devoirForm = { title: '', course: '', dueDate: this.dateIsoPourJour(this.activeDay), notes: '' };
                    this.devoirFormError = '';
                    this.devoirModalOpen = true;
                },

                ouvrirAjoutDevoirDepuisCours(cours) {
                    if (this.offlineMode || !navigator.onLine) return;
                    this.devoirForm = {
                        title: '',
                        course: cours.matiere || '',
                        dueDate: cours.date || this.dateIsoPourJour(this.activeDay),
                        notes: ''
                    };
                    this.devoirFormError = '';
                    this.devoirModalOpen = true;
                },

                fermerAjoutDevoir() {
                    if (this.devoirSaving) return;
                    this.devoirModalOpen = false;
                    this.devoirFormError = '';
                },

                async enregistrerDevoir() {
                    if (this.devoirSaving || this.offlineMode || !navigator.onLine) return;
                    const title = this.devoirForm.title.trim();
                    if (!title) {
                        this.devoirFormError = 'Indique ce que tu dois faire.';
                        return;
                    }
                    this.devoirSaving = true;
                    this.devoirFormError = '';
                    try {
                        const response = await fetch(this.apiUrl('/api/homework'), {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
                            body: JSON.stringify({
                                action: 'add',
                                title,
                                course: this.devoirForm.course.trim(),
                                dueDate: this.devoirForm.dueDate,
                                notes: this.devoirForm.notes.trim()
                            })
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.error || 'Impossible d’enregistrer le devoir.');
                        this.devoirs = Array.isArray(data.items) ? data.items : this.devoirs;
                        this.devoirModalOpen = false;
                        this.sauvegarderHorsLigne();
                        this.verifierRappels();
                    } catch (error) {
                        this.devoirFormError = error instanceof Error ? error.message : 'Impossible d’enregistrer le devoir.';
                    } finally {
                        this.devoirSaving = false;
                    }
                },

                async basculerDevoir(devoir) {
                    await this.modifierDevoir({ action: 'complete', id: devoir.id, completed: !devoir.completed });
                },

                async supprimerDevoir(devoir) {
                    if (!window.confirm(`Supprimer « ${devoir.title} » ?`)) return;
                    await this.modifierDevoir({ action: 'delete', id: devoir.id });
                },

                async modifierDevoir(payload) {
                    if (this.offlineMode || !navigator.onLine) return;
                    this.devoirsError = '';
                    try {
                        const response = await fetch(this.apiUrl('/api/homework'), {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
                            body: JSON.stringify(payload)
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.error || 'Impossible de modifier le devoir.');
                        this.devoirs = Array.isArray(data.items) ? data.items : this.devoirs;
                        this.sauvegarderHorsLigne();
                        this.verifierRappels();
                    } catch (error) {
                        this.devoirsError = error instanceof Error ? error.message : 'Impossible de modifier le devoir.';
                    }
                },

                formaterDateDevoir(value) {
                    if (!value) return '';
                    const date = new Date(`${value}T12:00:00`);
                    return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString('fr-FR', {
                        weekday: 'short', day: 'numeric', month: 'short'
                    });
                },

                dateIsoPourJour(jour) {
                    const index = Object.keys(this.joursMapping).indexOf(jour);
                    const janvierQuatre = new Date(Date.UTC(this.annee, 0, 4));
                    const lundi = new Date(janvierQuatre);
                    lundi.setUTCDate(janvierQuatre.getUTCDate() + (this.semaine - 1) * 7 - 6 + Math.max(0, index));
                    return lundi.toISOString().slice(0, 10);
                },

                matieresDuSemestre(semestre) {
                    return MATIERES_IUT.filter(matiere => matiere.semestre === semestre);
                },

                matieresHorsReferentiel() {
                    const references = new Set(MATIERES_IUT.map(matiere => matiere.intitule));
                    const emploi = Object.values(this.edtParSemaine)
                        .flatMap(semaine => Object.values(semaine || {}).flat())
                        .map(cours => String(cours?.matiere || '').trim())
                        .filter(matiere => matiere && !references.has(matiere));
                    if (this.devoirForm.course && !references.has(this.devoirForm.course)) emploi.push(this.devoirForm.course);
                    return [...new Set(emploi)]
                        .sort((a, b) => a.localeCompare(b, 'fr'));
                },

                devoirsParMatiere() {
                    const groups = new Map();
                    this.devoirs.forEach(devoir => {
                        const course = String(devoir.course || '').trim() || 'Autres devoirs';
                        if (!groups.has(course)) groups.set(course, { course, items: [], pending: 0, nextDue: '' });
                        const group = groups.get(course);
                        group.items.push(devoir);
                        if (!devoir.completed) {
                            group.pending += 1;
                            if (devoir.dueDate && (!group.nextDue || devoir.dueDate < group.nextDue)) group.nextDue = devoir.dueDate;
                        }
                    });
                    return [...groups.values()]
                        .map(group => ({
                            ...group,
                            resume: group.nextDue
                                ? `Prochaine échéance : ${this.formaterDateDevoir(group.nextDue)}`
                                : (group.pending ? 'Aucune échéance renseignée' : 'Tous les devoirs sont terminés')
                        }))
                        .sort((a, b) => (b.pending - a.pending) || a.course.localeCompare(b.course, 'fr'));
                },

                analyserEvaluation(summary, description = {}, location = '') {
                    const source = `${summary || ''} ${description.Spe || ''} ${description.Prof || ''} ${location || ''}`;
                    const explicit = /\b(?:DS|devoir\s+sur\s+table|contr[oô]le|partiel|examen|[ée]val(?:uation)?|test|CC)\b/i.test(source);
                    const multiRooms = this.aPlusieursValeurs(description.Salle || location, true);
                    const multiTeachers = this.aPlusieursValeurs(description.Prof || '', false);
                    if (explicit) {
                        return { evaluation: true, evaluationType: /\bDS\b/i.test(source) ? 'DS' : 'ÉVALUATION', evaluationReason: 'Évaluation indiquée par GPU' };
                    }
                    if (multiRooms || multiTeachers) {
                        const reason = multiRooms && multiTeachers
                            ? 'Évaluation probable : plusieurs salles et enseignants'
                            : (multiRooms ? 'Évaluation probable : plusieurs salles' : 'Évaluation probable : plusieurs enseignants');
                        return { evaluation: true, evaluationType: 'À CONFIRMER', evaluationReason: reason };
                    }
                    return { evaluation: false, evaluationType: '', evaluationReason: '' };
                },

                aPlusieursValeurs(value, isRoom) {
                    const text = String(value || '').trim();
                    if (!text) return false;
                    if (/\s*(?:\/|,|;|\+|\bet\b)\s*/i.test(text)) return true;
                    if (isRoom) {
                        const rooms = text.match(/\b[A-Z]\d{3}[A-Z-]*\b/gi) || [];
                        return new Set(rooms.map(room => room.toUpperCase())).size > 1;
                    }
                    return false;
                },

                estEvaluationCours(cours) {
                    return cours?.manualDs === true || cours?.evaluation === true;
                },

                libelleEvaluationCours(cours) {
                    return cours?.manualDs ? 'DS CONFIRMÉ' : (cours?.evaluationType || 'ÉVALUATION');
                },

                raisonEvaluationCours(cours) {
                    return cours?.manualDs ? 'DS confirmé manuellement' : (cours?.evaluationReason || '');
                },

                prochainesEvaluations() {
                    const now = new Date();
                    const seen = new Set();
                    return Object.values(this.edtParSemaine)
                        .flatMap(semaine => Object.values(semaine || {}).flat())
                        .filter(cours => this.estEvaluationCours(cours) && cours.date)
                        .filter(cours => {
                            const compactDate = String(cours.date).replaceAll('-', '');
                            const compactTime = String(cours.heure_tri || '00:00').replace(':', '').padEnd(4, '0');
                            const date = this.parserDateIcal(`${compactDate}T${compactTime}00`);
                            return Boolean(date && !Number.isNaN(date.getTime()) && date >= now);
                        })
                        .sort((a, b) => `${a.date}${a.heure_tri}`.localeCompare(`${b.date}${b.heure_tri}`))
                        .filter(cours => {
                            if (seen.has(cours.code_brut)) return false;
                            seen.add(cours.code_brut);
                            return true;
                        })
                        .slice(0, 4);
                },

                formatDateEvaluation(evaluation) {
                    const date = this.parserDateIcal(String(evaluation.date || '').replaceAll('-', ''));
                    return !date || Number.isNaN(date.getTime()) ? evaluation.date : date.toLocaleDateString('fr-FR', {
                        timeZone: 'Europe/Paris', weekday: 'short', day: 'numeric', month: 'short'
                    });
                },

                allerAEvaluation(evaluation) {
                    const date = this.parserDateIcal(String(evaluation.date || '').replaceAll('-', ''));
                    if (!date || Number.isNaN(date.getTime())) return;
                    this.semaine = semaineIso(date);
                    this.annee = anneeSemaineIso(date);
                    this.mettreAJourJours();
                    this.edt = this.edtParSemaine[this.cleSemaine()] || this.edt;
                    this.activeDay = this.jourDansFuseau(date) || this.activeDay;
                },

                mettreAJourProfilGpu(profile) {
                    if (!profile || typeof profile !== 'object') return;
                    if (typeof profile.name === 'string' && profile.name.trim()) {
                        this.profileName = profile.name.trim();
                    }
                    if (typeof profile.studentClass === 'string' && profile.studentClass.trim()) {
                        this.profileClass = profile.studentClass.trim();
                    }
                },

                async chargerAbsences(forceRefresh = false) {
                    if (this.absencesLoaded || this.absencesLoading) return;
                    this.absencesLoading = true;
                    this.absencesError = '';
                    try {
                        const response = await fetch(this.apiUrl('/api/absences'), {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                numeroEtudiant: this.numEtudiant.trim(),
                                password: this.password,
                                forceRefresh
                            })
                        });
                        const responseText = await response.text();
                        let data;
                        try {
                            data = JSON.parse(responseText);
                        } catch {
                            throw new Error(response.ok
                                ? 'Réponse absences invalide.'
                                : `Le proxy a répondu HTTP ${response.status}. Redémarre app/backend/proxy.py.`);
                        }
                        if (!response.ok) throw new Error(data.error || 'Impossible de charger les absences.');
                        if (!Array.isArray(data.absences)) throw new Error('Réponse absences invalide.');
                        this.absences = data.absences.map(absence => this.normaliserAbsence(absence));
                        this.absencesLoaded = true;
                    } catch (error) {
                        this.absencesError = error instanceof Error ? error.message : 'Impossible de charger les absences.';
                    } finally {
                        this.absencesLoading = false;
                    }
                },

                async actualiserAbsences() {
                    this.absencesLoaded = false;
                    this.absences = [];
                    await this.chargerAbsences(true);
                },

                nombreAbsencesNonJustifiees() {
                    return this.absences.filter(absence => !absence.justifiee).length;
                },

                absencesTriees() {
                    return [...this.absences].sort((a, b) => Number(Boolean(a.justifiee)) - Number(Boolean(b.justifiee)) || String(b.debut || '').localeCompare(String(a.debut || '')));
                },

                nombreUesConcernees() {
                    return new Set(this.absences
                        .map(absence => String(absence.ue || '').trim())
                        .filter(Boolean)).size;
                },

                absenceKey(absence, index) {
                    return `${absence.debut || ''}|${absence.fin || ''}|${absence.ue || ''}|${index}`;
                },

                normaliserAbsence(absence) {
                    const start = absence.heure_debut || this.extraireHeure(absence.debut);
                    const end = absence.heure_fin || this.extraireHeure(absence.fin);
                    const module = absence.module || '';
                    const course = absence.cours || this.nomCoursDepuisModule(module);
                    return {
                        ...absence,
                        ue: absence.ue || this.ueDepuisModule(module),
                        cours: course,
                        heure_debut: start,
                        heure_fin: end,
                        duree: absence.duree || this.calculerDuree(start, end)
                    };
                },

                ueDepuisModule(module) {
                    const match = String(module).match(/\bUE\s*([A-Z0-9][A-Z0-9._ -]*)/i);
                    return match ? `UE ${match[1].trim().replace(/\s+/g, ' ')}` : '';
                },

                nomCoursDepuisModule(module) {
                    const names = {
                        SYS1: "Systèmes d'exploitation",
                        DEV1: 'Initiation au développement',
                        BD1: 'Introduction aux bases de données',
                        WEB1: "Développement d'interfaces web",
                        GPO1: 'Gestion de projet et des organisations',
                        ECO1: 'Économie',
                        MD1: 'Mathématiques discrètes',
                        COM1: 'Communication',
                        ANG1: 'Anglais',
                        'SAE1.5': 'Recueil de besoins',
                        'SAE1.3': "Installation d'un poste pour le développement"
                    };
                    const entry = Object.entries(names).find(([code]) =>
                        new RegExp(`\\b${code.replace('.', '\\.')}\\b`, 'i').test(String(module)));
                    return entry ? entry[1] : module;
                },

                calculerDuree(start, end) {
                    if (!start || !end) return '';
                    const toMinutes = value => Number(value.slice(0, 2)) * 60 + Number(value.slice(3));
                    const minutes = Math.max(0, toMinutes(end) - toMinutes(start));
                    return `${Math.floor(minutes / 60)}h${String(minutes % 60).padStart(2, '0')}`;
                },

                dureeTotaleAbsences() {
                    const minutes = this.absences.reduce((total, absence) => {
                        const match = String(absence.duree || '').match(/^(\d+)h(\d{2})$/);
                        return total + (match ? Number(match[1]) * 60 + Number(match[2]) : 0);
                    }, 0);
                    return `${Math.floor(minutes / 60)}h${String(minutes % 60).padStart(2, '0')}`;
                },

                formatAbsenceDate(absence) {
                    if (absence.date) return absence.date;
                    const match = String(absence.debut || '').match(/^(\d{2})-(\d{2})-(\d{4})/);
                    if (!match) return 'Date inconnue';
                    const mois = [
                        'janvier', 'février', 'mars', 'avril', 'mai', 'juin',
                        'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'
                    ];
                    return `${match[1]} ${mois[Number(match[2]) - 1]} ${match[3]}`;
                },

                formatAbsenceTime(absence) {
                    const debut = absence.heure_debut || this.extraireHeure(absence.debut);
                    const fin = absence.heure_fin || this.extraireHeure(absence.fin);
                    return debut && fin ? `${debut} → ${fin}` : 'Horaire indisponible';
                },

                extraireHeure(value) {
                    const match = String(value || '').match(/\s(\d{1,2})h(\d{2})$/);
                    return match ? `${match[1].padStart(2, '0')}:${match[2]}` : '';
                },

                async chargerEmploiDuTempsDynamique(semaineDemandee = this.semaine, forceRefresh = false, anneeDemandee = this.annee) {
                    if (window.location.protocol === 'file:') {
                        throw new Error('Lancez app/backend/proxy.py puis ouvrez http://localhost:8000/app/frontend/edt_final_satellys_semaine_42.html.');
                    }
                    const key = this.cleSemaine(semaineDemandee, anneeDemandee);
                    if (this.edtParSemaine[key] && !forceRefresh) {
                        this.edt = this.edtParSemaine[key];
                        return;
                    }
                    if (this.requeteEnCours) this.requeteEnCours.abort();
                    const controller = new AbortController();
                    this.requeteEnCours = controller;
                    const timeout = setTimeout(() => controller.abort(), 20000);
                    let response;
                    try {
                        response = await fetch(this.apiUrl('/api/emploi-du-temps'), {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                numeroEtudiant: this.numEtudiant.trim(),
                                password: this.password,
                                semaine: String(semaineDemandee),
                                annee: String(anneeDemandee),
                                forceRefresh
                            }),
                            signal: controller.signal
                        });
                    } catch (error) {
                        if (error.name === 'AbortError') {
                            throw new Error('Le serveur Satellys ne répond pas. Vérifiez que le proxy Python est lancé.');
                        }
                        throw new Error('Impossible de joindre le serveur local. Vérifiez le port 8000 et votre connexion.');
                    } finally {
                        clearTimeout(timeout);
                        if (this.requeteEnCours === controller) this.requeteEnCours = null;
                    }
                    if (!response.ok) {
                        let details = '';
                        try {
                            details = (await response.json()).error || '';
                        } catch {
                            details = await response.text();
                        }
                        throw new Error(details || 'Le proxy n’a pas pu charger l’emploi du temps.');
                    }
                    const data = await response.json();
                    if (!Array.isArray(data.events)) throw new Error('Réponse invalide du proxy.');
                    this.mettreAJourProfilGpu(data.profile);
                    const emploi = this.convertirEvenements(data.events);
                    Object.values(emploi).flat().forEach(cours => {
                        cours.manualDs = this.courseMarks[cours.code_brut] === true;
                    });
                    if (Object.values(emploi).flat().length || !this.edtParSemaine[key]) {
                        this.detecterChangementsEdt(semaineDemandee, emploi, anneeDemandee);
                    }
                    this.edtParSemaine[key] = emploi;
                    if (this.semaine === semaineDemandee && this.annee === anneeDemandee) this.edt = emploi;
                    this.offlineMode = false;
                    this.sauvegarderHorsLigne();
                    this.verifierRappels();
                },

                apiUrl(path) {
                    return window.location.protocol === 'capacitor:'
                        ? `https://edt-iutlr.dev${path}`
                        : path;
                },

                async prechargerSemaine(numero, annee = this.annee) {
                    if (!this.isLoggedIn || this.edtParSemaine[this.cleSemaine(numero, annee)]) return;
                    try {
                        await this.chargerEmploiDuTempsDynamique(numero, false, annee);
                    } catch (error) {
                        if (error.name !== 'AbortError') console.warn('Préchargement indisponible.', error);
                    }
                },

                commencerGlissement(event) {
                    this.debutGlissementX = event.changedTouches[0].clientX;
                },

                async terminerGlissement(event) {
                    if (this.debutGlissementX === null || this.loading) return;
                    const distance = event.changedTouches[0].clientX - this.debutGlissementX;
                    this.debutGlissementX = null;
                    if (Math.abs(distance) < 60) return;
                    await this.changerSemaine(distance < 0 ? 1 : -1);
                },

                terminerGlissementJour(event) {
                    if (this.debutGlissementX === null) return;
                    const distance = event.changedTouches[0].clientX - this.debutGlissementX;
                    this.debutGlissementX = null;
                    if (Math.abs(distance) < 60) return;
                    const jours = Object.keys(this.joursMapping);
                    const index = jours.indexOf(this.activeDay);
                    const prochainIndex = index + (distance < 0 ? 1 : -1);
                    if (prochainIndex >= 0 && prochainIndex < jours.length) this.activeDay = jours[prochainIndex];
                },

                convertirEvenements(events) {
                    const nomsJours = ['Dimanche', 'Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'];
                    const jours = nomsJours.slice(1, 6);
                    const result = Object.fromEntries(jours.map(jour => [jour, []]));
                    events.forEach(event => {
                        const start = this.parserDateIcal(event.dtstart);
                        const end = this.parserDateIcal(event.dtend);
                        const jour = start ? this.jourDansFuseau(start) : '';
                        if (!start || !end || !result[jour]) return;
                        const summary = event.summary || 'Cours Informatique';
                        const description = event.description || {};
                        const evaluation = this.analyserEvaluation(summary, description, event.location);
                        const startTime = start.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Paris' });
                        const endTime = end.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Paris' });
                        result[jour].push({
                            matiere: this.nomMatiere(summary, description.Spe),
                            type: /\bAutonomie\b/i.test(summary) ? 'Autonomie'
                                : /\bTP\b/i.test(summary) ? 'TP'
                                : /\bTD\b/i.test(summary) ? 'TD' : 'CM',
                            salle: description.Salle || event.location || 'IUT',
                            prof: description.Prof || '',
                            heure: `${startTime} - ${endTime}`,
                            heure_tri: startTime,
                            date: this.dateDansFuseau(start, 'Europe/Paris'),
                            ...evaluation,
                            code_brut: event.uid || `${event.dtstart}-${summary}`
                        });
                    });
                    jours.forEach(jour => result[jour].sort((a, b) => a.heure_tri.localeCompare(b.heure_tri)));
                    return result;
                },

                parserDateIcal(value) {
                    const match = String(value).trim().match(/^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})?)?(Z|[+-]\d{4})?$/i);
                    if (!match) return null;
                    const year = Number(match[1]);
                    const month = Number(match[2]) - 1;
                    const day = Number(match[3]);
                    const hour = Number(match[4] || 0);
                    const minute = Number(match[5] || 0);
                    const second = Number(match[6] || 0);
                    const zone = match[7] || '';
                    const targetAsUtc = Date.UTC(year, month, day, hour, minute, second);
                    if (/^Z$/i.test(zone)) return new Date(targetAsUtc);
                    if (zone) {
                        const sign = zone[0] === '+' ? 1 : -1;
                        const offset = (Number(zone.slice(1, 3)) * 60 + Number(zone.slice(3, 5))) * sign;
                        return new Date(targetAsUtc - offset * 60000);
                    }
                    let instant = targetAsUtc;
                    const format = new Intl.DateTimeFormat('en-GB', {
                        timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit',
                        hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
                    });
                    for (let attempt = 0; attempt < 2; attempt += 1) {
                        const parts = Object.fromEntries(format.formatToParts(new Date(instant)).map(part => [part.type, part.value]));
                        const representedAsUtc = Date.UTC(Number(parts.year), Number(parts.month) - 1, Number(parts.day), Number(parts.hour), Number(parts.minute), Number(parts.second));
                        instant += targetAsUtc - representedAsUtc;
                    }
                    return new Date(instant);
                },

                dateDansFuseau(date, timeZone = 'Europe/Paris') {
                    const parts = new Intl.DateTimeFormat('en-CA', {
                        timeZone, year: 'numeric', month: '2-digit', day: '2-digit'
                    }).formatToParts(date);
                    const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
                    return `${values.year}-${values.month}-${values.day}`;
                },

                jourDansFuseau(date, timeZone = 'Europe/Paris') {
                    return new Intl.DateTimeFormat('fr-FR', { timeZone, weekday: 'long' })
                        .format(date).replace(/^./, letter => letter.toLocaleUpperCase('fr-FR'));
                },

                nomMatiere(summary, details = '') {
                    const source = `${summary || ''} ${details || ''}`.normalize('NFD')
                        .replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z0-9]/g, '');
                    if (source.includes('ACCOMP')) return 'Accompagnement';
                    const entry = MATIERES_IUT.find(matiere => [matiere.gpu, matiere.pn]
                        .some(code => source.includes(String(code).normalize('NFD')
                            .replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z0-9]/g, ''))));
                    if (entry) return entry.intitule;
                    return summary.split(' / ')[0] || 'Cours Informatique';
                },

                parserEmploiDuTemps(document) {
                    const jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi'];
                    const result = Object.fromEntries(jours.map(jour => [jour, []]));
                    let currentDay = 'Lundi';

                    document.querySelectorAll('tr').forEach(row => {
                        const rowText = row.textContent || '';
                        const matchingDay = jours.find(jour => rowText.includes(jour));
                        if (matchingDay) currentDay = matchingDay;

                        row.querySelectorAll('td, th').forEach(cell => {
                            const text = Array.from(cell.querySelectorAll('*'))
                                .reduce((value, element) => value, cell.textContent || '')
                                .replace(/\s+/g, ' ')
                                .trim()
                                .split(' ')
                                .join(' | ');
                            if (!text.includes('Caractéristiques')) return;

                            const blocks = text.split(/(?=\bS1_[A-Z0-9_]+)/);
                            blocks.forEach(block => {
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
                    const hourMatch = text.match(/(\d{1,2}h\d{2}\s*a\s*\d{1,2}h\d{2})/i);
                    if (!hourMatch) return null;
                    const [start, end] = hourMatch[1].toLowerCase().split(/\s*a\s*/).map(hour => hour.replace('h', ':'));
                    const type = text.includes('Autonomie') ? 'Autonomie'
                        : text.includes('TP') ? 'TP'
                        : text.includes('TD') ? 'TD' : 'CM';
                    const roomMatch = text.match(/Salle\(s\)\s*(?:\|\s*)*([A-Z0-9-]+)/);
                    const roomAlt = text.match(/\b(C\d{3}|D\d{3}[A-Z]*|D\d{3}(?:-Bis)?)\b/);
                    const profMatch = text.match(/Enseignant\(s\)\s*(?:\|\s*)*([A-Za-z]+)/);
                    const profAlt = text.match(/\b(JMBo|EmMo|CMa|RCh|PCr|CAla|EDu|CeLa|IMo|FAB)\b/);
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
                        matiere: subject, type, salle: (roomMatch?.[1] || roomAlt?.[1] || 'IUT').replace('---', '').trim(),
                        prof: type === 'Autonomie' ? '' : (profMatch?.[1] || profAlt?.[1] || ''),
                        heure: `${start} - ${end}`, heure_tri: start, code_brut: text.slice(0, 40)
                    };
                }
            }
        }
