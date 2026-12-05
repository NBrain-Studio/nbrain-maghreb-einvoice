# `nbrain-maghreb-einvoice` — North Africa E-Invoicing SDK: Morocco DGI (`Article 145-IX` `ICE` & UBL 2.1) & Tunisia TTN `El Fatoora` (`TEIF` XML, 3-Decimal Millime, Cascading `FODEC` & `Timbre`) + RubyGem

Engineered by **[Eng. Nadeem Mohamed Badr El-Din](https://nadeembadr.com)** ([ORCID `0009-0005-5836-2631`](https://orcid.org/0009-0005-5836-2631)) — Founder of **[NBrain (`nbra.in`)](https://nbra.in)**.

Extends **NBrain's** deterministic e-invoicing suite from Egypt, Levant, and the GCC across **North Africa (Morocco & Tunisia)** — plus a **RubyGems (`nbrain_mena_einvoice.gemspec`)** package:

- **Tunisia TTN `El Fatoora` (`TEIF v2.0` XML):** Enforces `Matricule Fiscal` structure (`1234567A/A/M/000`), exact 3-decimal `TND` Millime rounding, cascading `1%` industrial `FODEC` into the `19%/13%/7%` `TVA` base, and post-TVA `1.000 TND` `Droit de Timbre`.
- **Morocco DGI (`Article 145-IX` / `xHub`):** Decomposes and validates 15-digit `ICE` identifiers (`9` enterprise + `4` establishment + `2` control) and statutory `20% / 14% / 10% / 7%` `MAD` VAT.
