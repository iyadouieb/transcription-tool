# Transfert de l'Application

## Pour Transférer sur un Autre Ordinateur

### Étape 1: Préparer le Dossier
1. Assurez-vous que le dossier `transcription-tool` contient:
   - `install.bat` ← **Fichier principal**
   - `setup.py`
   - `launcher.py`
   - `transcribe.py`
   - `requirements.txt`
   - `logo.png`
   - `icon.png`
   - Tous les autres fichiers

2. Compressez le dossier (ZIP) si vous voulez le partager facilement

### Étape 2: Sur le Nouvel Ordinateur

#### Installation Automatique (Recommandé)
1. **Extrayez le dossier** n'importe où (Bureau, Documents, etc.)
2. **Double-cliquez `install.bat`**
3. **Attendez la fin** (2-10 minutes selon la connexion Internet)
4. **C'est fini!** Un raccourci apparaît sur le bureau

#### Installation Manuelle
Si `install.bat` ne fonctionne pas:
1. Ouvrez un Terminal (cmd.exe)
2. Naviguez dans le dossier: `cd C:\path\to\transcription-tool`
3. Exécutez: `python setup.py`
4. Attendez la fin

### Étape 3: Utiliser l'Application

**Double-cliquez le raccourci "Outil de Transcription" sur votre bureau**

ou

**Double-cliquez `Launch Transcription Tool.bat` dans le dossier**

---

## Ce que `install.bat` Fait Automatiquement

✅ Vérifie que Python est installé
✅ Installe toutes les dépendances (`pip install -r requirements.txt`)
✅ Convertit `icon.png` en `icon.ico`
✅ Crée le raccourci de bureau avec l'icône personnalisée
✅ Affiche un résumé de l'installation

---

## Prérequis sur le Nouvel Ordinateur

- **Python 3.8+** ([télécharger](https://www.python.org))
  - Important: Cochez "Add Python to PATH" lors de l'installation
- **Windows 7 ou plus récent**
- **Connexion Internet** (pour le premier lancement)
- **Microphone**

---

## Fichiers Importants

| Fichier | Utilité |
|---------|---------|
| `install.bat` | **Lancez ceci en premier!** Installe tout |
| `setup.py` | Script Python d'installation |
| `launcher.py` | Interface graphique (French) |
| `transcribe.py` | Moteur de transcription |
| `requirements.txt` | Liste des dépendances Python |
| `logo.png` | Logo de l'interface |
| `icon.png` | Icône du raccourci de bureau |
| `Launch Transcription Tool.bat` | Lance l'app après installation |

---

## Taille de Transfert

- **Dossier complet:** ~600 MB
- **Après installation:** +4-8 GB (modèles AI téléchargés)

---

## Dépannage

**Installation bloquée?**
- Assurez-vous que Python est dans PATH
- Redémarrez l'ordinateur après l'installation de Python
- Essayez d'exécuter `setup.py` manuellement

**Pas de raccourci sur le bureau?**
- L'installation s'est peut-être arrêtée
- Lancez `python create_shortcut.py` manuellement
- Ou lancez `Launch Transcription Tool.bat` depuis le dossier

**L'app démarre mais n'enregistre pas?**
- Vérifiez votre microphone dans les paramètres Windows
- Vérifiez les permissions d'accès microphone
- Essayez une autre application d'enregistrement pour tester

---

## Questions Fréquentes

**Q: Combien de temps l'installation prend?**
- Les dépendances: 2-5 minutes
- Premier lancement de l'app: 5-15 minutes (télécharge les modèles AI)
- Lancements suivants: 30 secondes

**Q: Puis-je utiliser une clé USB?**
- Oui! Copiez le dossier sur la clé USB
- Extrayez sur le nouvel ordinateur
- Lancez `install.bat`

**Q: L'application peut-elle fonctionner offline?**
- Oui, après le premier lancement
- Les modèles se stockent localement
- Pas besoin de connexion Internet ensuite

**Q: Dois-je réinstaller à chaque utilisation?**
- Non! L'installation se fait une seule fois
- Après, lancez simplement le raccourci

---

## Support

Si vous rencontrez des problèmes:
1. Consultez les messages d'erreur affichés
2. Vérifiez que Python est bien installé
3. Essayez de lancer `setup.py` manuellement pour plus de détails
4. Vérifiez `TRANSFERT.md` et `INSTALLATION.md`

---

**C'est tout! Vous avez maintenant l'Outil de Transcription de Réunion sur votre nouvel ordinateur.**
