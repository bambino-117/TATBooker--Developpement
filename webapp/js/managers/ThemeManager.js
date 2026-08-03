/**
 * ThemeManager - Gestion du thème clair/sombre
 */
const ThemeManager = {
    async init() {
        let themeToApply = 'light'; // Thème par défaut
        if (window.ApiService) {
            try {
                // On vérifie si la persistance est activée pour charger le thème sauvegardé
                const persist = await ApiService.getSetting('persist_active_theme');
                if (persist === 'True') {
                    const savedTheme = await ApiService.getSetting('active_theme', 'Employee');
                    if (savedTheme === 'dark' || savedTheme === 'light') {
                        themeToApply = savedTheme;
                    }
                }
            } catch (error) {
                console.error("[ThemeManager] Erreur au chargement du thème initial, utilisation du thème par défaut.", error);
            }
        }
        this.applyTheme(themeToApply);
    },

    async toggleTheme() {
        const currentTheme = document.body.classList.contains('theme-dark') ? 'dark' : 'light';
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        this.applyTheme(newTheme);
        
        // Sauvegarder si l'option persist_active_theme est activée
        if (window.ApiService) {
            try {
                const persist = await ApiService.getSetting('persist_active_theme');
                if (persist === 'True') {
                    await ApiService.saveSetting('active_theme', newTheme, 'Employee');
                    UiService.showToast(`Thème '${newTheme}' sauvegardé.`, 'info', 2000);
                }
            } catch (error) {
                console.error("[ThemeManager] Erreur lors de la sauvegarde du thème:", error);
                UiService.showToast("Erreur de sauvegarde du thème.", "error");
            }
        }
    },

    applyTheme(theme) {
        if (theme === 'dark') {
            document.body.classList.add('theme-dark');
        } else {
            document.body.classList.remove('theme-dark');
        }
        this.updateThemeIcon(theme);
    },

    updateThemeIcon(theme) {
        const btn = document.getElementById('global-theme-toggle-btn');
        if (btn) {
            btn.textContent = theme === 'dark' ? '☀️' : '🌙';
        }
    }
};

window.ThemeManager = ThemeManager;
