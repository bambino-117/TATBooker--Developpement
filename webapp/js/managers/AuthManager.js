/**
 * AuthManager - Gestion de la transition et de l'authentification (Obj 55)
 */
const AuthManager = {
    /**
     * État du "Se souvenir de moi"
     */
    _rememberMe: false,

    /**
     * La date d'expiration pour la session "Remember Me".
     * @type {Date|null}
     */
    _rememberMeExpires: null,

    /**
     * Initialise l'état persistant depuis le stockage local.
     */
    init() {
        const saved = localStorage.getItem('tat_remember_me');
        const expires = localStorage.getItem('tat_remember_me_expires');
        this._rememberMe = saved === 'true' && expires && new Date(expires) > new Date();
        this._rememberMeExpires = this._rememberMe ? new Date(expires) : null;
        console.log(`[AuthManager] État "Remember Me" restauré : ${this._rememberMe} (Expire le: ${this._rememberMeExpires ? this._rememberMeExpires.toLocaleString() : 'Jamais'})`);
    },

    /**
     * Initialise les écouteurs pour les éléments d'authentification (ex: mot de passe oublié)
     * dans le contexte de l'application principale, si nécessaire.
     */
    bindEvents() {
        const passInput = document.getElementById('splash-pass') || document.getElementById('login-pass');
        const vToggle = document.getElementById('remember-me-v');
        const eyeToggle = document.getElementById('toggle-password');
        const forgotBtn = document.getElementById('forgot-password-btn');
        const userInput = document.getElementById('splash-user') || document.getElementById('login-user');

        console.log('[AuthManager] Éléments splash:', {
            eyeToggle: !!eyeToggle,
            forgotBtn: !!forgotBtn,
        });

        // Application de l'état visuel au chargement
        if (vToggle) this._updateToggleUI(vToggle);
        if (userInput && this._rememberMe) {
            userInput.value = localStorage.getItem('tat_last_user') || '';
        }

        if (vToggle) {
            vToggle.onclick = () => {
                this._rememberMe = !this._rememberMe;
                this._updateToggleUI(vToggle);
                if (this._rememberMe) {
                    const expiresDate = this._addMonths(new Date(), 1);
                    this._rememberMeExpires = expiresDate;
                    localStorage.setItem('tat_remember_me', 'true');
                    localStorage.setItem('tat_remember_me_expires', expiresDate.toISOString());
                } else {
                    this._rememberMeExpires = null;
                    localStorage.setItem('tat_remember_me', 'false');
                    localStorage.removeItem('tat_remember_me_expires');
                    localStorage.removeItem('tat_last_user');
                }
                console.log('[AuthManager] rememberMe changé:', this._rememberMe);
            };
        }

        if (eyeToggle && passInput) {
            eyeToggle.onclick = () => {
                const isPassword = passInput.type === 'password';
                passInput.type = isPassword ? 'text' : 'password';
                eyeToggle.style.color = isPassword ? 'var(--primary)' : '#888';
            };
        }

        if (forgotBtn) {
            forgotBtn.onclick = async () => {
                const username = (document.getElementById('splash-user') || document.getElementById('login-user'))?.value?.trim();
                console.log('[AuthManager] Clic sur mot de passe oublié pour:', username);
                if (!username) {
                    UiService.showToast('Veuillez saisir votre nom d\'utilisateur.', 'warning');
                    return;
                }
                const res = await ApiService.call('request_forgot_password', username);
                if (res && res.success) {
                    UiService.showToast(`Requête envoyée à ${res.superior}`, 'info');
                    const container = document.getElementById('splash-login-container');
                    if (container) container.style.display = 'none';
                    const logs = document.querySelector('.Logs');
                    if (logs) logs.style.opacity = '1';
                }
            };
        }
    },

    _updateToggleUI(el) {
        el.style.color = this._rememberMe ? '#2ecc71' : '#888';
        el.style.textShadow = this._rememberMe ? '0 0 8px rgba(46, 204, 113, 0.5)' : 'none';
        el.style.transform = this._rememberMe ? 'scale(1.2)' : 'scale(1)';
    },

    prepareTransition() {
        console.log('[AuthManager] Début de la transition vers l\'authentification...');

        const logs = document.querySelector('.Logs');
        const progress = document.querySelector('.progress_bar_empty');
        if (logs) logs.style.opacity = '0';
        if (progress) progress.style.opacity = '0';

        setTimeout(() => {
            const loginContainer = document.getElementById('splash-login-container');
            if (loginContainer) {
                loginContainer.style.opacity = '1';
                loginContainer.style.pointerEvents = 'auto';
            }

            console.log('[AuthManager] Interface d\'authentification prête.');
        }, 500);
    },

    /**
     * Ajoute un nombre de mois à une date en tenant compte des fins de mois.
     * @param {Date} date - La date de départ.
     * @param {number} months - Le nombre de mois à ajouter.
     * @returns {Date} La nouvelle date.
     * @private
     */
    _addMonths(date, months) {
        const d = new Date(date);
        d.setDate(1); // Évite les problèmes de fin de mois (ex: 31 janvier + 1 mois = 3 mars)
        d.setMonth(d.getMonth() + months);
        // Réinitialise le jour au dernier jour du mois précédent, puis au jour original
        const originalDay = date.getDate();
        d.setDate(Math.min(originalDay, this._daysInMonth(d.getFullYear(), d.getMonth())));
        return d;
    },

    _updateToggleUI(el) {
        el.style.color = this._rememberMe ? '#2ecc71' : '#888';
        el.style.textShadow = this._rememberMe ? '0 0 8px rgba(46, 204, 113, 0.5)' : 'none';
        el.style.transform = this._rememberMe ? 'scale(1.2)' : 'scale(1)';
    },

    /**
     * Calcule le nombre de jours dans un mois donné.
     * @param {number} year - L'année.
     * @param {number} month - Le mois (0-11).
     * @returns {number} Le nombre de jours dans le mois.
     * @private
     */
    _daysInMonth(year, month) {
        return new Date(year, month + 1, 0).getDate();
    },

    /**
     * Indique si l'option "Remember Me" est activée et toujours valide.
     * @returns {boolean}
     */
    isRememberMeActive() {
        return this._rememberMe && this._rememberMeExpires && this._rememberMeExpires > new Date();
    },
};

window.AuthManager = AuthManager;