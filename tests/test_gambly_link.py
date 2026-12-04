import json
import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import gambly_link as G  # noqa: E402


def slip(names, n=None, perfect=True, sid="abc123"):
    n = len(names) if n is None else n
    return {"sharedBetSlipId": sid,
            "bookSlipWizard": {"2": {"requestedCount": len(names), "matchedCount": n, "perfectMatch": perfect}},
            "betAbstracts": [{"bookId": 2, "team": {"name": x}, "player": None, "price": -150} for x in names]
            + [{"bookId": 1, "team": {"name": "Someone Else"}, "player": None}]}


def _text():
    L = {"label": "Luka Doncic: 30+ Points -215 (46%)", "kind": "prop"}
    assert G.leg_text(L) == "Luka Doncic 30+ Points"
    assert G.leg_name(L) == "Luka Doncic"
    M = {"label": "New York Islanders ML", "kind": "ml"}
    assert G.leg_text(M) == "New York Islanders moneyline"
    assert G.leg_name(M) == "New York Islanders"
    assert G.ask_for(["A moneyline", "B moneyline"]) == "2 leg parlay on FanDuel: A moneyline and B moneyline"


def _check():
    assert G.check(slip(["New York Islanders", "St. Louis Blues"]), 2, ["Islanders", "Blues"]) == ""
    assert "matched 1 of 2" in G.check(slip(["New York Islanders", "x"], n=1), 2)
    assert "matched" in G.check(slip(["A", "B"], perfect=False), 2)
    assert G.check(slip(["New York Islanders", "St. Louis Blues"]), 2, ["Islanders", "Kings"]) == "not matched: Kings"
    # only FanDuel legs count
    assert G.check(slip(["New York Islanders"]), 1, ["Someone Else"]) == "not matched: Someone Else"


def _ticket(tmp_path):
    p = tmp_path / "ticket_script.json"
    p.write_text(json.dumps([{"label": "Islanders ML", "kind": "ml"}, {"label": "Blues ML", "kind": "ml"}]))
    asked = []
    url, why = G.ticket(str(p), run=lambda a: asked.append(a) or slip(["New York Islanders", "St. Louis Blues"]))
    assert url == "https://gambly.com/share-bet/abc123" and why == ""
    assert (tmp_path / "ticket_script.json.gambly").read_text().strip() == url
    assert asked[0] == "2 leg parlay on FanDuel: Islanders moneyline and Blues moneyline"
    os.remove(str(p) + ".gambly")
    url, why = G.ticket(str(p), run=lambda a: slip(["New York Islanders", "Chicago Blackhawks"]))
    assert url is None and "Blues" in why and not os.path.exists(str(p) + ".gambly")


def _ufc(tmp_path):
    f = tmp_path / "ufc_picks.json"
    f.write_text(json.dumps({"600": {"Israel Adesanya": "Strong: why"}}))
    url, _ = G.ufc("600", "Strong parlay", ["Israel Adesanya"], run=lambda a: slip(["Israel Adesanya"]), picks_path=str(f))
    d = json.loads(f.read_text())
    assert d["600"]["_links"]["Strong parlay"] == url and d["600"]["Israel Adesanya"] == "Strong: why"


def _links(tmp_path):
    import publish_scripts as P
    import ufc_tab as U
    t = tmp_path / "t.json"
    (tmp_path / "t.json.gambly").write_text("https://gambly.com/share-bet/abc123\n")
    assert P.gambly(str(t)) == "https://gambly.com/share-bet/abc123"
    (tmp_path / "t.json.gambly").write_text("javascript:alert(1)")
    assert P.gambly(str(t)) is None
    ev = {"id": "600", "name": "Card", "date": "2026-12-05T18:00Z", "status": {"type": {"state": "pre"}},
          "competitions": []}
    fetch = lambda url: {"events": [ev]}
    d = U.build(fetch=fetch, prices=[], picks={"600": {"_links": {"Strong parlay": "https://gambly.com/share-bet/x1",
                                                                 "bad": "http://evil"}}})
    assert d["cards"][0]["links"] == {"Strong parlay": "https://gambly.com/share-bet/x1"}


class GamblyLink(unittest.TestCase):
    def _tmp(self, f):
        with tempfile.TemporaryDirectory() as d:
            f(pathlib.Path(d))

    def test_leg_text_and_name(self):
        _text()

    def test_check_rejects_partial_or_wrong_slips(self):
        _check()

    def test_ticket_writes_checked_link_only(self):
        self._tmp(_ticket)

    def test_ufc_link_stored_per_card(self):
        self._tmp(_ufc)

    def test_links_reach_the_tabs(self):
        self._tmp(_links)


if __name__ == "__main__":
    unittest.main()
