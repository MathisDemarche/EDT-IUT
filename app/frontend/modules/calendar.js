window.SatellysCalendar = {
    semaineIso(date) {
        const parts = new Intl.DateTimeFormat('en-CA', {
            timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit'
        }).formatToParts(date);
        const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
        const utcDate = new Date(Date.UTC(Number(values.year), Number(values.month) - 1, Number(values.day)));
        const weekday = utcDate.getUTCDay() || 7;
        utcDate.setUTCDate(utcDate.getUTCDate() + 4 - weekday);
        const yearStart = new Date(Date.UTC(utcDate.getUTCFullYear(), 0, 1));
        return Math.ceil((((utcDate - yearStart) / 86400000) + 1) / 7);
    },

    anneeSemaineIso(date) {
        const parts = new Intl.DateTimeFormat('en-CA', {
            timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit'
        }).formatToParts(date);
        const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
        const utcDate = new Date(Date.UTC(Number(values.year), Number(values.month) - 1, Number(values.day)));
        utcDate.setUTCDate(utcDate.getUTCDate() + 4 - (utcDate.getUTCDay() || 7));
        return utcDate.getUTCFullYear();
    }
};
