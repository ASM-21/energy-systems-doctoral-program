PYTHON ?= python

PROJECTS := \
	projects/energy-economics/merit-order-dispatch \
	projects/energy-economics/market-design-sequence \
	projects/energy-economics/energy-reserve-cooptimization \
	projects/energy-economics/storage-arbitrage \
	projects/energy-economics/non-exporting-btm-storage \
	projects/energy-economics/stochastic-robust-capacity-planning \
	projects/energy-economics/utility-regulatory-economics \
	projects/energy-economics/unit-commitment \
	projects/energy-economics/market-power-screens \
	projects/energy-economics/resource-adequacy-capacity \
	projects/energy-economics/climate-damages-discounting \
	projects/policy-analysis/pa-distribution-interconnection-capstone \
	projects/policy-analysis/interconnection-queueing \
	projects/power-systems/two-node-congestion \
	projects/power-systems/three-bus-dc-power-flow \
	projects/power-systems/three-bus-dc-opf \
	projects/power-systems/ac-power-flow-newton \
	projects/power-systems/der-interconnection-screens \
	projects/power-systems/radial-der-hosting-capacity \
	projects/power-systems/flexible-interconnection \
	projects/power-systems/frequency-response-dynamics \
	projects/power-systems/stochastic-adequacy \
	projects/power-systems/network-flow-resilience \
	projects/power-systems/transmission-expansion-benefits \
	projects/power-systems/ac-feasibility-of-dc-opf \
	projects/econometrics/ols-energy-demand \
	projects/econometrics/eia-state-residential-panel \
	projects/econometrics/competing-risks-survival \
	projects/econometrics/randomized-experiments \
	projects/econometrics/difference-in-differences \
	projects/econometrics/synthetic-control \
	projects/econometrics/interrupted-time-series

.PHONY: test docs clean

test:
	@set -e; for project in $(PROJECTS); do \
		echo "=== Testing $$project ==="; \
		(cd $$project && $(PYTHON) -m pip install -q -r requirements.txt && $(PYTHON) -m unittest discover -s . -p 'test_*.py' -v); \
	done

docs:
	$(PYTHON) scripts/prepare_docs.py
	mkdocs build --strict

clean:
	rm -rf site site_docs
