"""Rigged soft-3D puppets: well-formed SVG, complete rigs, candidate-only by default, renderer integration."""
import xml.etree.ElementTree as ET

import pytest

from poppyville.animation import rig_motion as rm
from poppyville.animation.lab import build_lab_html
from poppyville.animation.puppets import ALL, approve_puppet, build_puppet, inline, write_candidates
from poppyville.production.compose import build_project, puppet_art

NS = "{http://www.w3.org/2000/svg}"


@pytest.mark.parametrize("cid", ALL)
def test_every_puppet_is_valid_svg_with_its_rig_parts(cid):
    svg, rig = build_puppet(cid)
    tree = ET.fromstring(inline(svg, "t"))
    ids = {el.get("id") for el in tree.iter() if el.get("id")}
    for part in rig["parts"]:
        assert f"t-{part}" in ids, f"{cid} lacks {part}"
    for part in rig["pivots"]:
        assert f"t-{part}" in ids, f"{cid} has a pivot for a missing part {part}"
    assert "PFX" not in inline(svg, "t")
    assert rig["status"].startswith("CANDIDATE")
    assert len(tree.findall(f".//{NS}g[@class='pv-eye']")) == 2
    # hidden-by-default parts stay hidden in a still image
    for part in ("lid-l", "lid-r", "mouth-open"):
        el = next(e for e in tree.iter() if e.get("id") == f"t-{part}")
        assert el.get("opacity") == "0"


def test_puppets_are_deterministic():
    assert build_puppet("sophie") == build_puppet("sophie")


def test_write_candidates_never_approves(tmp_path):
    write_candidates(tmp_path)
    for cid in ALL:
        folder = tmp_path / "assets/characters" / cid
        assert (folder / "puppet-candidate.svg").is_file() and (folder / "rig.json").is_file()
        assert not (folder / "puppet.svg").exists()
        assert puppet_art(tmp_path, cid) == (None, False)
        art, ok = puppet_art(tmp_path, cid, use_candidates=True)
        assert art.name == "puppet-candidate.svg" and ok is False
    approve_puppet(tmp_path, "leo")
    assert puppet_art(tmp_path, "leo") == (tmp_path / "assets/characters/leo/puppet.svg", True)


def test_rig_motion_turns_parts_around_their_joints():
    _, rig = build_puppet("oliver")
    js = "\n".join(rm.action("p", rig, "wave", 1.0, 3.0))
    x, y = rig["pivots"]["arm-r"]
    assert f'svgOrigin": "{x} {y}"' in js and "#p-arm-r" in js
    walk = "\n".join(rm.action("p", rig, "walk_in", 0.0, 2.0))
    assert "#p-leg-l" in walk and "#p-leg-r" in walk and "#p-arm-l" in walk
    talk = rm.talk("p", 0.0, 1.0)
    assert sum("mouth-open" in t for t in talk) >= 4
    assert any("lid-l" in t for t in rm.blinks("p", 10.0))
    _, dog = build_puppet("charlie")
    assert any("#p-tail" in t for t in rm.idle("p", dog, 5.0))


def test_lab_page_holds_every_character():
    page = build_lab_html()
    for cid in ALL:
        assert f'id="lab-{cid}-head"' in page
    assert "CANDIDATE ART" in page and "gsap" in page


def test_renderer_inlines_candidates_only_for_tech_tests(tmp_path, ep3, bible, locations):
    write_candidates(tmp_path)
    meta = build_project(ep3, bible, locations, tmp_path, tmp_path / "hf", use_candidates=True)
    assert meta["approved_character_art"] is False      # candidates never count as approved
    html = "".join(p.read_text(encoding="utf-8") for p in (tmp_path / "hf/compositions").glob("*.html"))
    assert "pv-rigged" in html and "svgOrigin" in html and "PLACEHOLDER ·" not in html
    assert "TECH TEST · CANDIDATE ART" in html
    plain = build_project(ep3, bible, locations, tmp_path, tmp_path / "hf2")
    html2 = "".join(p.read_text(encoding="utf-8") for p in (tmp_path / "hf2/compositions").glob("*.html"))
    assert plain["approved_character_art"] is False and "pv-rigged" not in html2 and "PLACEHOLDER" in html2
