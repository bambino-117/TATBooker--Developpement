/**
 * NotificationManager.js
 * Composant global pour la gestion des messages d'alerte (Toasts) et des notifications.
 */

class NotificationManager {
    constructor() {
        this.container = null;
        this._setupContainer();
    }

    _setupContainer() {
        const create = () => {
            if (!document.getElementById('tat-notification-container')) {
                this.container = document.createElement('div');
                this.container.id = 'tat-notification-container';
                Object.assign(this.container.style, {
                    position: 'fixed',
                    top: '20px',
                    right: '20px',
                    zIndex: '1000',
                    maxWidth: '350px',
                    pointerEvents: 'none'
                });
                if (document.body) {
                    document.body.appendChild(this.container);
                } else {
                    console.error("[NotificationManager] document.body introuvable lors de l'initialisation.");
                }
            } else {
                this.container = document.getElementById('tat-notification-container');
            }
        };

        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', create);
        } else {
            create();
        }
    }

    show(message, type = 'info', duration = 4000, title = '') { // Ajout du paramètre title

        const toast = document.createElement('div');
        toast.className = `tat-toast tat-toast-${type}`;
        toast.style.pointerEvents = 'auto';

        const icon = this._getIcon(type);

        toast.innerHTML = `
            <div class="toast-content">
                <span class="toast-icon">${icon}</span>
                <span class="toast-text">${message}</span>
                ${title ? `<strong class="toast-title">${title}</strong>` : ''}
            </div>
            <button class="toast-close" aria-label="Fermer la notification">×</button>
        `;

        const closeButton = toast.querySelector('.toast-close');
        if (closeButton) {
            closeButton.addEventListener('click', () => toast.remove());
        }

        this.container.appendChild(toast);
        requestAnimationFrame(() => toast.classList.add('toast-show'));

        setTimeout(() => {
            toast.classList.add('toast-fade-out');
            toast.addEventListener('animationend', () => toast.remove());
        }, duration);
    }

    showToast(message, type = 'info', duration = 4000, title = '') { // Ajout du paramètre title
        this.show(message, type, duration, title);
    }

    _getIcon(type) {
        switch (type) {
            case 'success': return '☆';
            case 'error': return '❌';
            case 'warning': return '⚠︎';
            case 'info': return 'ℹ';
            default: return '¤';
        }
    }

    success(msg, title = '') { this.show(msg, 'success', 4000, title); }
    error(msg, title = '') { this.show(msg, 'error', 4000, title); }
    warn(msg, title = '') { this.show(msg, 'warning', 6000, title); }
    info(msg, title = '') { this.show(msg, 'info', 4000, title); }
}

const notificationManager = new NotificationManager();

if (typeof window !== 'undefined') {
    window.notifications = notificationManager;
    window.NotificationManager = notificationManager;
}