FROM condaforge/miniforge3:26.9.4-0
WORKDIR /app
COPY environment.yml .
RUN conda env create -f environment.yml && conda clean -afy
# Use the env without `conda activate`: ROOT's activate script only sets ROOTSYS
ENV PATH=/opt/conda/envs/hep/bin:$PATH ROOTSYS=/opt/conda/envs/hep
COPY . .
RUN make build
CMD ["make", "test"]
