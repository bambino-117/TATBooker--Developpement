/**
 * VirtualKeyboardManager - Version standalone pour scripts classiques
 * Clavier virtuel sécurisé pour le Splash Screen
 */
class VirtualKeyboardManager {
    #targetInputId;
    #container;
    #grid;
    #caps = false;
    #showSymbols = false;
    #letters = [..."abcdefghijklmnopqrstuvwxyz"];
    #symbols = [
        "<", ">", "{", "}", "[", "]", "(", ")", "/", "\\", "|",
        ":", ";", ".", ",", "?", "!", "=", "+", "-", "*", "_",
        "%", "$", "#", "@", "^", "~", "`"
    ];
    #numbers = [..."0123456789"];

    constructor(targetInputId = 'login-pass') {
        this.#targetInputId = targetInputId;
        this.#container = null;
        this.#grid = null;
    }

    init(parentSelector) {
        const parent = document.querySelector(parentSelector);
        if (!parent) {
            console.error(`[VKM] Parent ${parentSelector} introuvable.`);
            return;
        }

        this.#injectStyles();
        this.#renderHTML(parent);
        this.renderKeys();
    }

    #injectStyles() {
        return; // Styles déjà injectés via CSS externe
    }

    #renderHTML(parent) {
        this.#container = document.createElement('div');
        this.#container.id = 'vkm-container';

        const toggle = document.createElement('div');
        toggle.id = 'vkm-toggle';
        toggle.innerHTML = '<div class="vkm-chevron"></div>';
        toggle.onclick = () => this.toggle();

        this.#grid = document.createElement('div');
        this.#grid.className = 'vkm-keys-grid';

        this.#container.appendChild(toggle);
        this.#container.appendChild(this.#grid);
        parent.appendChild(this.#container); // Attacher au body pour position fixed
    }

    renderKeys() {
        this.#grid.innerHTML = ''; // Nettoyage complet de la grille

        // Ligne 1: Caps et Symboles
        this.#createKey(this.#caps ? "CAPS: ON" : "caps: off", () => {
            this.#caps = !this.#caps;
            this.renderKeys();
        }, 'medium');

        this.#createKey(this.#showSymbols ? "ABC" : "?!#", () => {
            this.#showSymbols = !this.#showSymbols;
            this.renderKeys();
        }, 'medium');

        // Caractères
        const chars = this.#showSymbols ? this.#symbols : this.#letters;
        const shuffled = this.#shuffle([...chars]);

        shuffled.forEach(char => {
            const displayChar = this.#caps && !this.#showSymbols ? char.toUpperCase() : char;
            this.#createKey(displayChar, () => this.#handleKeyPress(displayChar));
        });

        // Ligne spéciale: Chiffres
        this.#createKey("0-9", () => {
            this.#showNumbers();
        }, 'wide');

        this.#createKey("␣ Espace", () => this.#handleKeyPress(" "), 'medium');
        this.#createKey("⌫", () => this.#backspace());
    }

    #showNumbers() {
        this.#grid.innerHTML = '';

        this.#createKey("← Retour", () => {
            this.renderKeys();
        }, 'wide');

        this.#numbers.forEach(num => {
            this.#createKey(num, () => this.#handleKeyPress(num));
        });
    }

    #createKey(text, callback, cssClass = '') {
        const keyEl = this.#createKeyElement(text, callback);
        if (cssClass) keyEl.classList.add(cssClass);
        this.#grid.appendChild(keyEl);
        return keyEl;
    }

    #createKeyElement(text, callback) {
        const keyEl = document.createElement('div');
        keyEl.className = 'vkm-key';
        keyEl.textContent = text;
        keyEl.onclick = (e) => {
            e.stopPropagation();
            callback();
            keyEl.classList.add('pressed');
            setTimeout(() => keyEl.classList.remove('pressed'), 100);
        };
        return keyEl;
    }

    #handleKeyPress(char) {
        const input = document.getElementById(this.#targetInputId);
        if (input) {
            input.value += char;
            input.dispatchEvent(new Event('input', { bubbles: true }));
            input.focus();
        }
    }

    #backspace() {
        const input = document.getElementById(this.#targetInputId);
        if (input && input.value.length > 0) {
            input.value = input.value.slice(0, -1);
            input.dispatchEvent(new Event('input', { bubbles: true }));
        }
    }

    #shuffle(array) {
        for (let i = array.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [array[i], array[j]] = [array[j], array[i]];
        }
        return array;
    }

    toggle(forceState) {
        if (this.#container) {
            if (typeof forceState === 'boolean') {
                this.#container.classList.toggle('open', forceState);
            } else {
                this.#container.classList.toggle('open');
            }
        }
    }
}

// Exposition globale pour compatibilité scripts classiques
window.VirtualKeyboardManager = VirtualKeyboardManager;
