window.SatellysFeatures = window.SatellysFeatures || {};
window.SatellysFeatures.homework = {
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
};
