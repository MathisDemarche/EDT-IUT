window.SatellysFeatures = window.SatellysFeatures || {};
window.SatellysFeatures.notes = {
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
};
