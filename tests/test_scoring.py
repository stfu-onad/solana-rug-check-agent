import copy
import unittest

from rugcheck import mock_data
from rugcheck.cli import run
from rugcheck.scoring import score_token

ADDR = mock_data.DEMO_ADDRESS


def report(token=None, info=None, holders=None):
    return score_token(ADDR, "demo", token or mock_data.token(ADDR),
                       info or mock_data.token_info(ADDR),
                       holders or mock_data.top_holders(ADDR),
                       mock_data.trending_pools())


class TestScoring(unittest.TestCase):
    def test_demo_token_passes(self):
        r = report()
        self.assertEqual(r.verdict, "pass")
        self.assertGreaterEqual(r.score, 70)
        self.assertEqual(len(r.checks), 5)
        self.assertTrue(all(c.source.startswith("GET /onchain") for c in r.checks))

    def test_honeypot_caps_score(self):
        info = copy.deepcopy(mock_data.token_info(ADDR))
        info["data"]["attributes"]["is_honeypot"] = True
        r = report(info=info)
        self.assertLessEqual(r.score, 10)
        self.assertEqual(r.verdict, "avoid")

    def test_active_authorities_flagged(self):
        info = copy.deepcopy(mock_data.token_info(ADDR))
        info["data"]["attributes"]["mint_authority"] = "SomeAuthority111"
        info["data"]["attributes"]["freeze_authority"] = "SomeAuthority111"
        r = report(info=info)
        self.assertTrue(any("Mint authority" in f for f in r.flags))
        self.assertTrue(any("Freeze authority" in f for f in r.flags))

    def test_thin_liquidity_and_concentration(self):
        token = copy.deepcopy(mock_data.token(ADDR))
        token["data"]["attributes"]["total_reserve_in_usd"] = "3000"
        holders = {"data": {"attributes": {"holders": [
            {"rank": 1, "address": "x", "percentage": "61.5"}]}}}
        r = report(token=token, holders=holders)
        self.assertEqual(r.verdict, "avoid")
        self.assertTrue(any("Thin liquidity" in f for f in r.flags))

    def test_cli_demo_run(self):
        r = run(ADDR, demo=True)
        self.assertEqual(r.mode, "demo")
        self.assertEqual(len(r.comparables), 3)


if __name__ == "__main__":
    unittest.main()


class TestLiveShapes(unittest.TestCase):
    def test_authority_no_and_honeypot_unknown(self):
        info = copy.deepcopy(mock_data.token_info(ADDR))
        info["data"]["attributes"].update(
            mint_authority="no", freeze_authority="no", is_honeypot="unknown")
        r = report(info=info)
        self.assertEqual(r.flags, [])
        self.assertIsNone(r.facts["mint_authority"])
        self.assertFalse(r.facts["is_honeypot"])
