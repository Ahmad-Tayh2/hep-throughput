# Run inside the `hep` conda env (environment.yml).
DATA := data/Run2012BC_DoubleMuParked_Muons.root
URL := root://eospublic.cern.ch//eos/opendata/cms/derived-data/AOD2NanoAODOutreachTool/Run2012BC_DoubleMuParked_Muons.root

.PHONY: data sample build test bench plots k8s-up k8s-down

data: $(DATA)
$(DATA):
	mkdir -p data && xrdcp $(URL) $@

sample: $(DATA)
	python -m src.make_sample

build: build/dimuon
build/dimuon: cpp/dimuon.cpp
	mkdir -p build && $$(root-config --cxx) -O2 -o $@ $< $$(root-config --cflags --libs)

test: build
	pytest -q

bench: build $(DATA)
	python -m benchmarks.run
	python -m benchmarks.plot_scaling
	python -m benchmarks.why_scaling > results/why_scaling.md

plots: $(DATA)
	python -m src.impl_columnar --input $(DATA) --output results/hist_columnar.txt
	python -m src.plot_spectrum
	python -m src.fit_z

# Part K: kind cluster (needs ~12 GB free disk), slim worker image loaded on the 2 worker nodes
k8s-up:
	docker build -t hep-dask -f k8s/Dockerfile.worker .
	kind create cluster --name hep --config k8s/kind-config.yaml
	kind load docker-image hep-dask --name hep --nodes hep-worker,hep-worker2

k8s-down:
	kind delete cluster --name hep
