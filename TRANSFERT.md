# Outil de Transcription de Réunion
# Meeting Transcription Tool

**Transcription en temps réel de vos réunions en français, anglais et 99+ autres langues.**

Real-time meeting transcription with automatic summarization - no GPU required!

---

## Installation Rapide (One-Click)

### Windows

1. **Extrayez le dossier** `transcription-tool` n'importe où sur votre ordinateur

2. **Double-cliquez sur `install.bat`**
   - Vérifie Python
   - Installe toutes les dépendances
   - Crée le raccourci sur le bureau
   - Tout se fait automatiquement!

3. **Attendez la fin** (peut prendre 5-10 minutes pour télécharger les modèles)

4. **Utilisez l'application:**
   - Double-cliquez le raccourci "Outil de Transcription" sur votre bureau
   - Ou lancez `Launch Transcription Tool.bat` dans le dossier

---

## Prérequis

- **Python 3.8+** ([télécharger](https://www.python.org))
- **Windows 7 ou plus récent**
- **Connexion Internet** (pour télécharger les modèles AI la première fois)
- **Microphone**

> **Important:** Lors de l'installation de Python, cochez "Add Python to PATH"

---

## Utilisation

### Lancer l'application

**Option 1 (Recommandé):** Double-cliquez le raccourci "Outil de Transcription" sur votre bureau

**Option 2:** Double-cliquez `Launch Transcription Tool.bat` dans le dossier

### Dans l'interface

1. **Choisissez la taille du modèle:**
   - `tiny` (ultra rapide, moins précis)
   - `base` (équilibré) ← recommandé
   - `small` (meilleur)
   - `medium` (haute qualité)
   - `large` (meilleure qualité, plus lent)

2. **Sélectionnez la langue:**
   - Détection automatique
   - Français, Anglais, Espagnol, Allemand, etc.

3. **Cochez "Générer un résumé"** si vous voulez un résumé automatique

4. **Cliquez "▶ Commencer l'enregistrement"**

5. **Parlez normalement** dans le microphone

6. **Appuyez sur Ctrl+C** pour arrêter

7. **La transcription** s'enregistre automatiquement dans le dossier `transcripts/`

---

## Fichiers

```
transcription-tool/
├── install.bat                          ← Double-cliquez pour installer
├── Launch Transcription Tool.bat        ← Lance l'application
├── setup.py                             ← Script d'installation
├── launcher.py                          ← Interface graphique
├── transcribe.py                        ← Moteur de transcription
├── create_shortcut.py                   ← Crée le raccourci
├── requirements.txt                     ← Liste des dépendances
├── logo.png                             ← Logo de l'application
├── icon.png                             ← Icône du raccourci
├── transcripts/                         ← Dossier des transcriptions
├── README.md                            ← Documentation
└── INSTALLATION.md                      ← Guide d'installation détaillé
```

---

## Fonctionnalités

✅ **Transcription en temps réel**
- Enregistre et transcrit simultanément
- Affiche les résultats au fur et à mesure

✅ **Support multilingue**
- Français, Anglais, Espagnol, Allemand, italien, Portugais, Chinois, Japonais, etc.
- Détection automatique de la langue

✅ **Résumé automatique**
- Génère un résumé du contenu transcrit
- Utilise l'IA (Facebook BART)

✅ **Flexible**
- Modèles de tailles différentes
- Compromis vitesse vs précision

✅ **Hors ligne**
- Aucun envoi de données
- Tout s'exécute localement

✅ **Gratuit**
- Open source
- Aucun abonnement

---

## Configuration Avancée

### Installer à partir du terminal

```bash
# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python launcher.py

# Enregistrer directement (sans interface)
python transcribe.py small fr --summarize
```

### Paramètres de ligne de commande

```bash
python transcribe.py [modèle] [langue] [--summarize]
```

Exemples:
```bash
python transcribe.py small fr              # Français, modèle small
python transcribe.py large en --summarize  # Anglais, résumé activé
python transcribe.py medium                # Auto-détection, résumé désactivé
```

---

## Dépannage

**Q: Python n'est pas reconnu**
- Vérifiez que Python est installé
- Lors de l'installation, cochez "Add Python to PATH"
- Redémarrez après l'installation de Python

**Q: L'application est très lente**
- Utilisez un modèle plus petit (tiny ou base)
- Fermez les autres applications
- SSD recommandé (plus rapide que HDD)

**Q: Pas de son enregistré**
- Vérifiez le volume de votre microphone
- Testez votre microphone dans les paramètres Windows
- Essayez un autre microphone

**Q: Les modèles AI ne téléchargent pas**
- Vérifiez votre connexion Internet
- Les modèles se stockent dans `~/.cache/huggingface/`
- Vous pouvez libérer de l'espace en supprimant les anciens modèles

**Q: Erreur Unicode/caractères spéciaux**
- Assurez-vous que vos fichiers utilisent UTF-8
- Les transcriptions sauvegardent en UTF-8 par défaut

---

## Espace disque requis

- **Dossier application:** ~500 MB
- **Modèle Whisper (base):** ~1.5 GB
- **Modèle Whisper (large):** ~3 GB
- **Modèle Résumé (BART):** ~1.6 GB
- **Total minimum:** ~4 GB (dépend des modèles utilisés)

---

## Performance

| Modèle | Vitesse | Précision | Taille |
|--------|---------|-----------|--------|
| tiny | ⚡⚡⚡ | ⭐⭐ | 400 MB |
| base | ⚡⚡ | ⭐⭐⭐ | 1.5 GB |
| small | ⚡ | ⭐⭐⭐⭐ | 2 GB |
| medium | 🐢 | ⭐⭐⭐⭐⭐ | 5 GB |
| large | 🐢🐢 | ⭐⭐⭐⭐⭐ | 3 GB |

*Temps de traitement par 10 secondes d'audio sur CPU standard*

---

## Transférer vers un autre ordinateur

1. Copiez le dossier `transcription-tool` entier
2. Sur le nouvel ordinateur, double-cliquez `install.bat`
3. C'est tout! Tout s'installe automatiquement

---

## Support

- Consultez `INSTALLATION.md` pour une installation détaillée
- Consultez `DESKTOP_SETUP.md` pour configurer le raccourci

---

## Licence

- Whisper: [MIT License](https://github.com/openai/whisper)
- BART: [Apache 2.0](https://github.com/facebookresearch/fairseq)

---

**Développé pour une transcription facile et rapide de vos réunions!**
