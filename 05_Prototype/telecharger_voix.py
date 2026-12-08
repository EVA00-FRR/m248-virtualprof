"""Installe les voix Piper utilisées par VirtualProf.

À lancer une seule fois, depuis le dossier 05_Prototype :

    python -m pip install -r requirements-voix.txt
    python telecharger_voix.py

Les modèles arrivent dans voix/ et pèsent environ 60 Mo chacun, soit à peu près
250 Mo en tout. Ils ne sont pas dans le dépôt Git : ils se retéléchargent.
Sans eux, VirtualProf utilise la voix du navigateur, comme avant.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from server import VOIX_DIR, VOIX_PIPER  # noqa: E402

try:
    from piper_tts.download_voices import download_voice
except ImportError:
    sys.exit("Piper n'est pas installé. Lance d'abord :\n"
             "    python -m pip install -r requirements-voix.txt")

VOIX_DIR.mkdir(exist_ok=True)
for langue, modele in VOIX_PIPER.items():
    fichier = VOIX_DIR / f"{modele}.onnx"
    if fichier.is_file():
        print(f"{langue} : {modele} déjà là ({fichier.stat().st_size // 1_000_000} Mo)")
        continue
    print(f"{langue} : téléchargement de {modele}…", flush=True)
    download_voice(modele, VOIX_DIR)
    print(f"   terminé ({fichier.stat().st_size // 1_000_000} Mo)")

print("\nTerminé. Relance le serveur : la voix du serveur remplace celle du navigateur.")
