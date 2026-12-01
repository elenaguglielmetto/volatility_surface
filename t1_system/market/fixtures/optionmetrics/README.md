# Fixture OptionMetrics SINTETICHE

Nessun dato reale. Generate da `t1_system/market/make_optionmetrics_fixtures.py`.
Le prime tre tabelle hanno esattamente le colonne delle esportazioni WRDS (Option Prices, Forward Price, Zero Coupon
Yield Curve); `truth.csv` serve solo ai test (sigma vera, scenario, flag attesi). secid 990001 e ticker SYNTHIDX
sono fittizi. I valori dei campi con semantica non verificata (codici AM/PM, div_convention, expiry_indicator,
index_flag, unità dei tassi) seguono le ipotesi DA CONFERMARE di `configs/optionmetrics_default.toml`.
