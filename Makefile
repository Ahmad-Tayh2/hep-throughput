# Run inside the `hep` conda env (environment.yml).
DATA := data/Run2012BC_DoubleMuParked_Muons.root
URL := root://eospublic.cern.ch//eos/opendata/cms/derived-data/AOD2NanoAODOutreachTool/Run2012BC_DoubleMuParked_Muons.root

.PHONY: data sample build test bench df102 plots k8s-up k8s-bench k8s-down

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

# Cross-check with ROOT tutorial df102 on the local file (it prints the events passing each cut)
df102: $(DATA)
	mkdir -p build && sed 's#root://eospublic.cern.ch//eos/opendata/cms/derived-data/AOD2NanoAODOutreachTool/#$(CURDIR)/data/#' \
	  $$(root-config --tutdir)/analysis/dataframe/df102_NanoAODDimuonAnalysis.C > build/df102_NanoAODDimuonAnalysis.C
	cd build && root -b -q -l df102_NanoAODDimuonAnalysis.C

plots: $(DATA)
	python -m src.impl_columnar --input $(DATA) --output results/hist_columnar.txt
	python -m src.plot_spectrum
	python -m src.fit_z

# Part K: kind cluster (needs ~12 GB free disk), slim worker image loaded on the 2 worker nodes
k8s-up:
	docker build -t hep-dask -f k8s/Dockerfile.worker .
	kind create cluster --name hep --config k8s/kind-config.yaml
	kind load docker-image hep-dask --name hep --nodes hep-worker,hep-worker2
	helm install --repo https://helm.dask.org --create-namespace -n dask-operator --version 2026.3.0 --wait dask-operator dask-kubernetes-operator
	kubectl apply -f k8s/dask-cluster.yaml
	# the DaskCluster status lags behind, so wait on the pods the operator creates
	kubectl wait --for=create pod -l dask.org/component=worker --timeout=120s
	kubectl wait --for=condition=Ready pod -l dask.org/cluster-name=hep --timeout=300s

# Same benchmarks plus #5 on the cluster (re-runs #1-#4 too). The port-forward lives only for this target.
k8s-bench: build $(DATA)
	kubectl port-forward svc/hep-scheduler 8786:8786 & pf=$$!; sleep 3; \
	python -m benchmarks.run --k8s && python -m benchmarks.plot_scaling --k8s; s=$$?; kill $$pf; exit $$s
	python -m benchmarks.why_dask > results/why_dask.md

k8s-down:
	kind delete cluster --name hep
