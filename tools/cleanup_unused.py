"""Аккуратная чистка проекта от лишних файлов. Ничего не удаляет, только ПЕРЕНОСИТ в папку _trash/.

  python3 tools/cleanup_unused.py            # показать, что будет перенесено (ничего не меняет)
  python3 tools/cleanup_unused.py --apply    # перенести в _trash/ с сохранением путей

Лишним считается: картинка из assets/, на которую нет ссылок в data/scenes.json (bg, img, flash)
и data/items.json (icon); резервные копии data/*.bak*; служебные остатки старых патчей.
Если после --apply игра и check_data.py работают, папку _trash/ можно удалить.
Если что-то нужно вернуть, перенесите файл из _trash/ обратно по тому же пути."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP_DIRS = {"fonts"}                       # шрифты не трогаем
STALE = ["data/corridor_patch.json", "tools/merge_corridor.py", "project_dump.txt"]


def referenced():
    refs = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("bg", "img") and isinstance(v, str):
                    refs.add(v)
                if k == "flash" and isinstance(v, str):      # «имя:сцена» -> assets/bg/имя.png
                    refs.add(f"assets/bg/{v.split(':')[0]}.png")
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(json.loads((ROOT / "data/scenes.json").read_text(encoding="utf-8")))
    for it in json.loads((ROOT / "data/items.json").read_text(encoding="utf-8")).values():
        if it.get("icon"):
            refs.add(it["icon"])
    return refs


def main():
    apply = "--apply" in sys.argv
    refs = referenced()
    victims = []
    for p in sorted((ROOT / "assets").rglob("*")):
        if p.is_file() and p.relative_to(ROOT / "assets").parts[0] not in KEEP_DIRS:
            if p.relative_to(ROOT).as_posix() not in refs:
                victims.append(p)
    victims += sorted((ROOT / "data").glob("*.bak*"))
    victims += [ROOT / s for s in STALE if (ROOT / s).exists()]
    if not victims:
        print("Лишних файлов нет.")
        return
    for p in victims:
        rel = p.relative_to(ROOT)
        print(("перенесён: " if apply else "лишний:    ") + rel.as_posix())
        if apply:
            dst = ROOT / "_trash" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dst))
    print(f"\nВсего: {len(victims)}." + ("" if apply else " Это пробный запуск, добавьте --apply, чтобы перенести."))


if __name__ == "__main__":
    main()
