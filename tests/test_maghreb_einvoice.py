import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nbrain_maghreb_einvoice import (
    calculate_morocco_dgi_invoice,
    calculate_tunisia_teif_totals,
    generate_tunisia_teif_xml,
    validate_morocco_ice,
    validate_tunisia_matricule_fiscal,
)


class TestMaghrebEInvoice(unittest.TestCase):
    def test_morocco_ice_and_20pct_vat(self):
        ice = validate_morocco_ice("001524367000089")
        self.assertTrue(ice["valid"])
        self.assertEqual(ice["enterprise_code"], "001524367")
        inv = calculate_morocco_dgi_invoice("1500.00", 20)
        self.assertEqual(inv["vat"], "300.00")
        self.assertEqual(inv["gross"], "1800.00")

    def test_tunisia_teif_cascading_fodec_millime_and_timbre(self):
        self.assertTrue(validate_tunisia_matricule_fiscal("1234567A/A/M/000")["valid"])
        # 1000.000 HT + 10.000 (1% FODEC) = 1010.000 TVA base -> 19% TVA = 191.900 + 1.000 Timbre = 1202.900 TTC!
        tot = calculate_tunisia_teif_totals("1000.000", vat_rate_pct=19, apply_fodec_1pct=True, stamp_duty_tnd="1.000")
        self.assertEqual(tot["tva_base"], "1010.000")
        self.assertEqual(tot["tva_amount"], "191.900")
        self.assertEqual(tot["total_ttc"], "1202.900")
        xml = generate_tunisia_teif_xml("TN-2026-01", "20261206", "1234567A/A/M/000", "NBrain Tunisie", "7654321B/A/M/000", "Client SA", "1000.000")
        self.assertIn("1202.900", xml)


if __name__ == "__main__":
    unittest.main()
