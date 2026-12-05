# frozen_string_literal: true
require "base64"

module NBrainMenaEInvoice
  RATES_BPS = {
    "SA" => [1500, 2], # Saudi ZATCA 15%
    "EG" => [1400, 2], # Egypt ETA 14%
    "AE" => [500,  2], # UAE Peppol 5%
    "BH" => [1000, 3], # Bahrain 10%
    "OM" => [500,  3], # Oman 5%
    "JO" => [1600, 3], # Jordan JoFotara 16%
    "MA" => [2000, 2], # Morocco DGI 20%
    "TN" => [1900, 3]  # Tunisia TEIF 19% (3-decimal TND millimes)
  }.freeze

  def self.valid_morocco_ice?(ice)
    !(/\A\d{15}\z/ =~ ice.to_s).nil?
  end

  def self.valid_tunisia_matricule_fiscal?(mf)
    !(/\A\d{7}[A-HJ-NP-Z]\/[APBDN]\/[MCPN]\/\d{3}\z/ =~ mf.to_s.strip.upcase).nil?
  end
end
