/**
 * ThemeManager - Gestion du thème clair/sombre
 */
const ThemeManager = {
    init() {
        const savedTheme = localStorage.getItem('tat_theme') || 'light';
        this.applyTheme(savedTheme);
    },

    toggleTheme() {
        const currentTheme = document.documentElement.classList.contains('theme-dark') ? 'dark' : 'light';
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        this.applyTheme(newTheme);
        
        // Sauvegarder si l'option persist_active_theme est activée
        if (window.ApiService) {
            ApiService.getSetting('persist_active_theme').then(persist => {
                if (persist === 'True') {
                    localStorage.setItem('tat_theme', newTheme);
                }
            });
        }
    },

    applyTheme(theme) {
        if (theme === 'dark') {
            document.documentElement.classList.add('theme-dark');
        } else {
            document.documentElement.classList.remove('theme-dark');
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
