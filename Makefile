
regime-backtest:
\tpython backtest_regime_v4.py

regime-manifest:
\tpython manifest_generator_v4.py

regime-evidence:
\tmake regime-backtest
\tmake regime-manifest
