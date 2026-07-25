/**
 * ExportService.js
 * Fournit des fonctions utilitaires pour exporter des données dans différents formats.
 */
const ExportService = {
    /**
     * Exporte les données dans le format spécifié et déclenche le dialogue de sauvegarde.
     * @param {string} format - Le format d'export ('csv', 'json', 'md').
     * @param {Array<object>} data - Le tableau d'objets à exporter.
     * @param {string} baseFilename - Le nom de base pour le fichier (sans extension).
     */
    exportData(format, data, baseFilename) {
        if (!data || data.length === 0) {
            UiService.showToast("Aucune donnée à exporter.", "warning");
            return;
        }

        let content = '';
        let fileExtension = 'txt';
        let filter = "Fichiers Texte (*.txt)|*.txt";

        switch (format) {
            case 'csv':
                content = this._toCSV(data);
                fileExtension = 'csv';
                filter = "Fichiers CSV (*.csv)|*.csv";
                break;
            case 'json':
                content = this._toJSON(data);
                fileExtension = 'json';
                filter = "Fichiers JSON (*.json)|*.json";
                break;
            case 'md':
                content = this._toMarkdown(data);
                fileExtension = 'md';
                filter = "Fichiers Markdown (*.md)|*.md";
                break;
            default:
                console.error(`[ExportService] Format d'export non supporté: ${format}`);
                UiService.showToast(`Format d'export non supporté: ${format}`, 'error');
                return;
        }

        const defaultFilename = `${baseFilename}.${fileExtension}`;
        ApiService.showSaveFileDialog(content, defaultFilename, filter, "utf-8-sig");
    },

    _toCSV(data) {
        const headers = Object.keys(data[0]);
        const csvRows = [headers.join(',')];
        data.forEach(row => {
            const values = headers.map(header => `"${String(row[header] ?? '').replace(/"/g, '""')}"`);
            csvRows.push(values.join(','));
        });
        return csvRows.join('\n');
    },

    _toJSON(data) { return JSON.stringify(data, null, 2); },

    _toMarkdown(data) {
        const headers = Object.keys(data[0]);
        const headerLine = `| ${headers.join(' | ')} |`;
        const separatorLine = `| ${headers.map(() => '---').join(' | ')} |`;
        const rows = data.map(row => `| ${headers.map(h => String(row[h] ?? '')).join(' | ')} |`);
        return [headerLine, separatorLine, ...rows].join('\n');
    }
};

window.ExportService = ExportService;