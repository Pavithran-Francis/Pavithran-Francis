import shutil
from pathlib import Path

from PIL import Image

from build import build

REPO = Path(__file__).resolve().parents[2]


def _fixture_repo(tmp_path):
    shutil.copy(REPO / "profile.yml", tmp_path / "profile.yml")
    shutil.copytree(REPO / "assets" / "icons", tmp_path / "assets" / "icons")
    (tmp_path / "assets" / "src").mkdir()
    Image.new("RGBA", (60, 60), (200, 150, 120, 255)).save(tmp_path / "assets" / "src" / "portrait.png")
    return tmp_path


def test_build_writes_every_asset_once(tmp_path):
    root = _fixture_repo(tmp_path)
    names = sorted(p.name for p in build(root))
    assert names == sorted(f"{stem}.svg" for stem in (
        "hero", "programme-header", "programme-1", "programme-2", "programme-3", "programme-4",
        "programme-5", "orchestra", "repertoire-header", "track-1", "track-2", "track-3",
        "ticket-linkedin", "ticket-email"))


def test_generated_assets_have_no_em_dashes(tmp_path):
    root = _fixture_repo(tmp_path)
    for p in build(root):
        assert "\u2014" not in p.read_text(encoding="utf-8"), p.name


def test_build_is_deterministic(tmp_path):
    root = _fixture_repo(tmp_path)
    first = {p.name: p.read_bytes() for p in build(root)}
    second = {p.name: p.read_bytes() for p in build(root)}
    assert first == second


def test_every_icon_slug_in_profile_is_vendored():
    import yaml

    profile = yaml.safe_load((REPO / "profile.yml").read_text(encoding="utf-8"))
    players = [p for s in profile["orchestra"]["sections"] for p in s["players"]]
    players += profile["orchestra"]["podium"]["players"]
    for p in players:
        assert ("icon" in p) != ("mono" in p), p
        if "icon" in p:
            assert (REPO / "assets" / "icons" / f"{p['icon']}.svg").exists(), p["icon"]


def test_takeover_card_is_built_only_when_its_photo_exists(tmp_path):
    root = _fixture_repo(tmp_path)
    assert "takeover.svg" not in {p.name for p in build(root)}
    Image.new("RGBA", (60, 60), (180, 160, 150, 255)).save(root / "assets" / "src" / "pattinson.png")
    assert "takeover.svg" in {p.name for p in build(root)}
