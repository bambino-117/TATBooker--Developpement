/**
 * utils.js - Utilitaires globaux pour TATBooker
 */

window.Utils = {
    /**
     * Configuration des formats de téléphone
     */
    phoneFormats: {
        '+33': '6 12 34 56 78',
        '+27': '82 123 4567',
        '+254': '712 345 678',
        '+255': '712 345 678',
        '+263': '71 234 5678',
        '+1': '202-555-0123',
        '+44': '7700 900123',
        '+228': '90 12 34 56',
        '+241': '01 12 34 56',
        '+243': '812 345 678',
        '+242': '05 123 45 67',
        '+257': '22 23 45 67',
        '+250': '788 123 456',
        '+229': '90 12 34 56',
        '+226': '70 12 34 56',
        '+223': '66 12 34 56',
        '+221': '77 123 45 67',
        '+225': '07 12 34 56 78',
        '+212': '6 12 34 56 78',
        '+222': '45 12 34 56',
        '+213': '5 12 34 56 78',
        '+216': '21 123 456',
        '+971': '50 123 4567',
        '+974': '3312 3456',
        '+20': '10 1234 5678',
        '+32': '470 12 34 56',
        '+31': '6 12345678',
        '+49': '151 12345678',
        '+34': '612 345 678',
        '+39': '312 345 6789',
        '+352': '621 123 456',
        '+41': '71 123 45 67',
        '+45': '12 34 56 78',
        '+46': '70 123 45 67',
        '+47': '912 34 567',
        '+48': '512 345 678',
        '+351': '912 345 678'
    },

    /**
     * Validation visuelle des champs
     */
    setupVisualValidation: function(input, type) {
        if (!input) return;
        input.addEventListener('input', (e) => {
            const val = e.target.value;
            if (type === 'name') {
                e.target.value = val.replace(/[^a-zA-ZÀ-ÿ\s\-\']/g, '');
            } else if (type === 'phone') {
                const prefixSelect = document.getElementById('contact-country-prefix');
                const pattern = (input.id === 'contact-phone' && prefixSelect) 
                    ? this.phoneFormats[prefixSelect.value] 
                    : null;
                
                const digits = val.replace(/\D/g, '');
                if (!pattern) {
                    e.target.value = digits;
                } else {
                    let formatted = '';
                    let dIdx = 0;
                    for (let i = 0; i < pattern.length && dIdx < digits.length; i++) {
                        if (pattern[i] === ' ' || pattern[i] === '-') formatted += pattern[i];
                        else formatted += digits[dIdx++];
                    }
                    e.target.value = formatted;
                }
                if (pattern) {
                    input.style.borderColor = (val.length === 0) ? "rgba(255, 255, 255, 0.1)" : 
                                             (val.length === pattern.length) ? "#2ECC71" : "#F39C12";
                }
            } else if (type === 'email') {
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                if (val === "") input.style.borderColor = "rgba(255, 255, 255, 0.1)";
                else input.style.borderColor = emailRegex.test(val) ? "#2ECC71" : "#E74C3C";
            }
        });
    },

    /**
     * Filtre une collection d'objets selon une requête
     */
    filterCollection: function(collection, query, fields) {
        if (!query) return collection;
        return collection.filter(item => 
            fields.some(field => item[field] && item[field].toString().toLowerCase().includes(query.toLowerCase()))
        );
    },

    /**
     * Calcule le nombre d'années écoulées depuis une date
     */
    getYearsSince: function(dateString) {
        const lastUpdate = new Date(dateString).getTime();
        return (Date.now() - lastUpdate) / (365.25 * 24 * 60 * 60 * 1000);
    }
};