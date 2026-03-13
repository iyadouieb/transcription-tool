# Installation et Configuration

## Configuration Initiale

### Étape 1: Installer les dépendances

```bash
pip install -r requirements.txt
```

Cette commande installe:
- `Pillow` pour l'affichage du logo
- Tous les autres paquets nécessaires

### Étape 2: Créer le raccourci sur le bureau

Vous avez deux options:

#### Option A: Utiliser le menu (Recommandé)
1. Double-cliquez sur `Launch Transcription Tool.bat`
2. Le menu affiche trois options:
   - **Option 1**: Lancer l'application directement
   - **Option 2**: Créer un raccourci sur le bureau
   - **Option 3**: Quitter
3. Choisissez `2` pour créer le raccourci
4. Un raccourci "Outil de Transcription" apparaîtra sur votre bureau

#### Option B: Créer manuellement le raccourci
1. Exécutez le script PowerShell:
   ```powershell
   powershell -ExecutionPolicy Bypass -File create_desktop_shortcut.ps1
   ```
2. Un raccourci sera créé sur votre bureau

### Étape 3: Utiliser l'application

Maintenant vous pouvez:
- **Double-cliquer** sur le raccourci "Outil de Transcription" sur votre bureau
- Ou double-cliquer sur `Launch Transcription Tool.bat` pour le menu

## Interface de l'Application

L'interface en français vous permet de:
1. **Choisir la taille du modèle**:
   - tiny (très rapide)
   - base (équilibré) - recommandé
   - small (meilleur)
   - medium (haute qualité)
   - large (meilleure qualité)

2. **Sélectionner la langue**:
   - Détection automatique
   - Français, Anglais, Espagnol, etc.

3. **Cocher "Générer un résumé"** pour créer un résumé automatique

4. **Cliquer sur "▶ Commencer l'enregistrement"**

## Fichiers Importants

- `logo.png` - Affichée au haut de l'interface
- `icon.ico` - Utilisée pour le raccourci du bureau
- `launcher.py` - L'interface graphique
- `create_desktop_shortcut.ps1` - Script PowerShell pour créer le raccourci
- `Launch Transcription Tool.bat` - Menu et lancement

## Dépannage

**L'interface n'affiche pas le logo:**
- Vérifiez que `logo.png` est dans le dossier `transcription-tool`
- Vérifiez que Pillow est installé: `pip install Pillow`

**Le raccourci sur le bureau n'utilise pas l'icône personnalisée:**
- Assurez-vous que `icon.ico` est présent dans le dossier
- Ou exécutez le script PowerShell pour convertir `logo.png` en `.ico`

**PowerShell refuse d'exécuter le script:**
- Utilisez: `powershell -ExecutionPolicy Bypass -File create_desktop_shortcut.ps1`

## Configuration Rapide (Une seule commande)

Après avoir installé les dépendances, exécutez:
```bash
python launcher.py
```

Ou utilisez le batch file:
```bash
Launch Transcription Tool.bat
```
