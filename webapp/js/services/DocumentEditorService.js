/**
 * DocumentEditorService.js
 * Gère l'affichage et les interactions avec l'éditeur de documents WYSIWYG (TinyMCE).
 */
const DocumentEditorService = {
    /**
     * Affiche l'éditeur dans une modale avec le contenu HTML fourni.
     * @param {string} title - Le titre de la fenêtre de l'éditeur.
     * @param {string} initialContent - Le contenu HTML initial à éditer.
     * @param {function(string): Promise<void>} onSave - Callback exécuté lors de la sauvegarde, reçoit le contenu HTML modifié.
     */
    open(title, initialContent, onSave) {
        const editorId = 'document-wysiwyg-editor';
        const bodyHtml = `
            <div style="display: flex; flex-direction: column; height: 100%;">
                <textarea id="${editorId}">${initialContent}</textarea>
            </div>
        `;

        // Utilise le ModalService pour afficher le conteneur
        ModalService.show({
            id: 'document-editor-modal',
            title: title,
            body: bodyHtml,
            footer: `
                <button class="btn-secondary" data-action="close-modal">Fermer</button>
                <button class="btn-primary" id="save-document-btn">Enregistrer & Exporter en PDF</button>
            `,
            width: '90vw',
            height: '90vh',
            onDisplay: () => {
                // Initialise TinyMCE une fois la modale affichée
                tinymce.init({
                    selector: `#${editorId}`,
                    // --- EXEMPLE DE CONFIGURATION PERSONNALISÉE ---
                    // 1. Liste des plugins activés. Moins de plugins = éditeur plus léger et plus rapide.
                    // Ajout de plugins pour plus de fonctionnalités : alignement, couleurs, recherche, plein écran...
                    plugins: 'link image table lists wordcount autosave searchreplace visualblocks code fullscreen insertdatetime media advlist autolink charmap preview',
                    
                    // 2. Configuration de la barre d'outils. '|' crée un séparateur.
                    toolbar: 'undo redo | styles | bold italic underline strikethrough | ' +
                             'forecolor backcolor | alignleft aligncenter alignright alignjustify | ' +
                             'bullist numlist outdent indent | link image media | ' +
                             'removeformat | charmap | preview | fullscreen | code',

                    // 3. Le menubar peut être personnalisé ou complètement désactivé pour une interface minimale.
                    // possible de le désactiver avec `false` ou de le réactiver.
                    // menubar: 'file edit view insert format tools table help',
                    menubar: false, // On garde une interface épurée pour l'instant

                    height: '100%',
                    skin: (document.body.classList.contains('theme-dark') ? 'oxide-dark' : 'oxide'),
                    content_css: (document.body.classList.contains('theme-dark') ? 'dark' : 'default'),
                    promotion: false, // Cache le message "Upgrade to TinyMCE"
                    branding: false, // Cache le logo TinyMCE
                    setup: (editor) => {
                        editor.on('init', () => {
                            // S'assure que l'éditeur prend toute la hauteur disponible
                            const container = editor.getContainer();
                            container.style.height = '100%';
                            const iframe = container.querySelector('iframe');
                            if (iframe) {
                                iframe.style.height = '100%';
                            }
                        });
                    }
                });

                // Lie l'événement de sauvegarde
                document.getElementById('save-document-btn').onclick = async () => {
                    const updatedContent = tinymce.get(editorId).getContent();
                    if (onSave && typeof onSave === 'function') {
                        await onSave(updatedContent);
                    }
                };
            },
            onClose: () => {
                // Très important : détruire l'instance de l'éditeur pour libérer la mémoire
                const editor = tinymce.get(editorId);
                if (editor) {
                    editor.destroy();
                }
            }
        });
    }
};

window.DocumentEditorService = DocumentEditorService;