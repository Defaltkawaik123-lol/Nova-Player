from pathlib import Path
import json
import hashlib
import re

ROOT = Path(__file__).resolve().parent

PLUGIN = {
    "id": "music",
    "name": "NOVA Music",
    "version": "1.1.0",
    "author": "NOVA Community",
    "description": "Музыкальный проигрыватель SoundCloud с очередью треков, плейлистами, перемешиванием, повтором и анимациями.",
    "icon": "♫",
    "entry": "plugin.py",
    "api_version": "1.0",
    "dependencies": ["PySide6-Addons"],
    "permissions": ["internet", "audio", "storage"],
    "tags": ["music", "soundcloud", "player", "музыка"]
}

source = ROOT / "plugin.py"
text = source.read_text(encoding="utf-8-sig")
compile(text, str(source), "exec")

source.write_bytes(text.encode("utf-8"))

files = [source]
assets = ROOT / "assets"

if assets.exists():
    for file in sorted(assets.iterdir()):
        if not file.is_file() or file.is_symlink():
            raise ValueError(str(file))

        if not re.fullmatch(
            r"[a-zA-Z0-9_-]{1,70}\.(png|jpg|jpeg|webp|svg|json|wav)",
            file.name
        ):
            raise ValueError(str(file))

        files.append(file)

if len(files) > 20:
    raise ValueError("Превышен лимит файлов")

if sum(x.stat().st_size for x in files) > 16000000:
    raise ValueError("Превышен размер плагина")

if any(x.stat().st_size > 5000000 for x in files):
    raise ValueError("Слишком большой файл")

PLUGIN["files"] = {
    f.relative_to(ROOT).as_posix():
    hashlib.sha256(f.read_bytes()).hexdigest()
    for f in files
}

(ROOT / "manifest.json").write_bytes(
    (json.dumps(PLUGIN, ensure_ascii=False, indent=4) + "\n").encode("utf-8")
)

(ROOT / ".gitattributes").write_bytes(
    b"plugin.py text eol=lf\nassets/** -text\n"
)

print("NOVA Music — сборка завершена")
print("Версия:", PLUGIN["version"])
print("Файлов:", len(files))
