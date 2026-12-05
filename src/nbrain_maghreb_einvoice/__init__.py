"""North Africa & Maghreb E-Invoicing Compliance Engine:
1. Morocco DGI (Article 145-IX / xHub): 15-digit ICE (9-digit enterprise + 4-digit establishment + 2-digit control), IF, RC & UBL 2.1 XML (20%, 14%, 10%, 7% MAD).
2. Tunisia TTN El Fatoora (TEIF XML): Matricule Fiscal (7 digits + letter / TVA code / category / 3-digit establishment),
   3-decimal TND Millime arithmetic (19%, 13%, 7% VAT), 1% industrial FODEC (cascading into VAT base!), and 1.000 TND Fiscal Stamp Duty (Droit de Timbre).
Engineered by Eng. Nadeem Mohamed Badr El-Din (https://nadeembadr.com) at NBrain (https://nbra.in).
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict
from xml.sax.saxutils import escape

MOROCCO_ICE_RE = re.compile(r"^\d{15}$")
# Official Tunisian Matricule Fiscal format: 7 digits + control letter + / + TVA code (A/P/B/D/N) + / + Category (M/C/P/N) + / + 3-digit establishment (000 for HQ)
TUNISIA_MF_RE = re.compile(r"^\d{7}[A-HJ-NP-Z]/[APBDN]/[MCPN]/\d{3}$")


def q_dec(val: str | Decimal, places: int) -> Decimal:
    q = Decimal("0.001") if places == 3 else Decimal("0.01")
    return Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP)


def validate_morocco_ice(ice: str) -> Dict[str, object]:
    clean = (ice or "").strip()
    if not MOROCCO_ICE_RE.fullmatch(clean):
        return {"valid": False, "reason": "Morocco ICE must be exactly 15 numeric digits"}
    return {
        "valid": True,
        "ice": clean,
        "enterprise_code": clean[:9],
        "establishment_code": clean[9:13],
        "control_digits": clean[13:15],
    }


def calculate_morocco_dgi_invoice(net_mad: str, vat_rate_pct: int = 20) -> Dict[str, str]:
    if vat_rate_pct not in (20, 14, 10, 7, 0):
        raise ValueError("Morocco DGI statutory VAT rates are 20%, 14%, 10%, 7%, or 0%")
    net = q_dec(net_mad, 2)
    vat = q_dec(net * Decimal(vat_rate_pct) / Decimal(100), 2)
    return {"currency": "MAD", "net": f"{net:.2f}", "vat_rate": f"{vat_rate_pct}%", "vat": f"{vat:.2f}", "gross": f"{(net + vat):.2f}"}


def validate_tunisia_matricule_fiscal(mf: str) -> Dict[str, object]:
    clean = (mf or "").strip().upper()
    ok = bool(TUNISIA_MF_RE.fullmatch(clean))
    return {"valid": ok, "matricule_fiscal": clean}


def calculate_tunisia_teif_totals(
    net_ht_tnd: str,
    vat_rate_pct: int = 19,
    apply_fodec_1pct: bool = False,
    stamp_duty_tnd: str = "1.000",
) -> Dict[str, str]:
    """Computes exact 3-decimal Tunisian Dinar (Millime) TEIF invoice totals.
    Crucial Tunisian Tax Law invariant: When 1% FODEC applies, FODEC is added to the taxable base BEFORE computing TVA (19%/13%/7%),
    whereas Droit de Timbre (1.000 TND) is added AFTER TVA!
    """
    if vat_rate_pct not in (19, 13, 7, 0):
        raise ValueError("Tunisia TTN statutory TVA rates are 19%, 13%, 7%, or 0%")
    ht = q_dec(net_ht_tnd, 3)
    fodec = q_dec(ht * Decimal("0.01"), 3) if apply_fodec_1pct else Decimal("0.000")
    tva_base = ht + fodec
    tva = q_dec(tva_base * Decimal(vat_rate_pct) / Decimal(100), 3)
    timbre = q_dec(stamp_duty_tnd, 3)
    ttc = ht + fodec + tva + timbre
    return {
        "currency": "TND",
        "net_ht": f"{ht:.3f}",
        "fodec_1pct": f"{fodec:.3f}",
        "tva_base": f"{tva_base:.3f}",
        "tva_amount": f"{tva:.3f}",
        "droit_de_timbre": f"{timbre:.3f}",
        "total_ttc": f"{ttc:.3f}",
    }


def generate_tunisia_teif_xml(
    invoice_id: str,
    issue_date_yyyymmdd: str,
    seller_mf: str,
    seller_name: str,
    buyer_mf: str,
    buyer_name: str,
    net_ht_tnd: str,
    apply_fodec_1pct: bool = True,
) -> str:
    if not validate_tunisia_matricule_fiscal(seller_mf)["valid"]:
        raise ValueError(f"Invalid Tunisian seller Matricule Fiscal: {seller_mf}")
    totals = calculate_tunisia_teif_totals(net_ht_tnd, vat_rate_pct=19, apply_fodec_1pct=apply_fodec_1pct)
    xml_str = f"""<?xml version="1.0" encoding="UTF-8"?>
<TEIF version="2.0" controllingAgency="TTN">
  <InvoiceHeader>
    <MessageSenderIdentifier type="I-01">{escape(seller_mf)}</MessageSenderIdentifier>
    <MessageRecieverIdentifier type="I-01">{escape(buyer_mf)}</MessageRecieverIdentifier>
  </InvoiceHeader>
  <InvoiceBody>
    <Bgm>
      <DocumentIdentifier>{escape(invoice_id)}</DocumentIdentifier>
      <DocumentType code="I-11">Facture</DocumentType>
    </Bgm>
    <Dtm><DateText format="yyyyMMdd" functionCode="I-31">{escape(issue_date_yyyymmdd)}</DateText></Dtm>
    <PartnerSection>
      <PartnerDetails functionCode="I-62"><Nad><PartnerName>{escape(seller_name)}</PartnerName></Nad></PartnerDetails>
      <PartnerDetails functionCode="I-64"><Nad><PartnerName>{escape(buyer_name)}</PartnerName></Nad></PartnerDetails>
    </PartnerSection>
    <InvoiceTax>
      <TaxDetails><TaxCode>FODEC</TaxCode><TaxAmount currency="TND">{totals['fodec_1pct']}</TaxAmount></TaxDetails>
      <TaxDetails><TaxCode>TVA19</TaxCode><TaxBase currency="TND">{totals['tva_base']}</TaxBase><TaxAmount currency="TND">{totals['tva_amount']}</TaxAmount></TaxDetails>
      <TaxDetails><TaxCode>TIMBRE</TaxCode><TaxAmount currency="TND">{totals['droit_de_timbre']}</TaxAmount></TaxDetails>
    </InvoiceTax>
    <InvoiceMoa>
      <AmountDetails type="HT" currency="TND">{totals['net_ht']}</AmountDetails>
      <AmountDetails type="TTC" currency="TND">{totals['total_ttc']}</AmountDetails>
    </InvoiceMoa>
  </InvoiceBody>
</TEIF>
"""
    ET.fromstring(xml_str.encode("utf-8"))
    return xml_str
