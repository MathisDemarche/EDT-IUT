window.SatellysFeatures = window.SatellysFeatures || {};
window.SatellysFeatures.absences = {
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
};
