#!/bin/bash

# TATBooker Bootstrapper pour macOS
# Ce script est lancé par l'application principale pour effectuer une mise à jour.
# Il attend que l'application se ferme, décompresse la nouvelle version, puis relance l'application.

# --- Arguments ---
INSTALLER_PATH="$1"
PARENT_PID="$2"

# --- Configuration du Logging ---
LOG_FILE="/tmp/tatbooker_updater.log"
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] - $1" >> "$LOG_FILE"
}

log "--- Début du processus de mise à jour ---"
log "Paquet: $INSTALLER_PATH"
log "PID Parent: $PARENT_PID"

# --- 1. Attendre la fermeture de l'application principale ---
log "Attente de la fermeture de TATBooker (PID: $PARENT_PID)..."
while ps -p "$PARENT_PID" > /dev/null; do
    sleep 1
done
log "Le processus parent (PID: $PARENT_PID) est terminé."

# --- 2. Décompresser et remplacer l'application ---
# On suppose que l'application est installée dans $HOME/TATBooker, comme le fait install.command
APP_DIR="$HOME/TATBooker"

if [ ! -d "$APP_DIR" ]; then
    log "ERREUR: Le dossier d'installation '$APP_DIR' est introuvable."
    log "--- Fin du processus de mise à jour (Échec) ---"
    exit 1
fi

if [ ! -f "$INSTALLER_PATH" ]; then
    log "ERREUR: Fichier d'installation introuvable à '$INSTALLER_PATH'."
    log "--- Fin du processus de mise à jour (Échec) ---"
    exit 1
fi

log "Décompression de la mise à jour dans '$APP_DIR'..."
# On suppose que le paquet est un .zip contenant les fichiers mis à jour.
# L'option -o force l'écrasement des fichiers existants.
if ! unzip -o "$INSTALLER_PATH" -d "$APP_DIR" >> "$LOG_FILE" 2>&1; then
    log "ERREUR: Échec de la décompression."
    log "--- Fin du processus de mise à jour (Échec) ---"
    exit 1
fi
log "Décompression terminée avec succès."

# --- 3. Nettoyage et Relancement ---
log "Nettoyage du paquet de mise à jour et relancement..."
rm -f "$INSTALLER_PATH"

# On utilise 'open' pour lancer le script dans un nouveau terminal.
open "$APP_DIR/launch.command"

log "--- Fin du processus de mise à jour (Succès) ---"

exit 0