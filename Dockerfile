FROM condaforge/miniforge3:latest

# Set the working directory
WORKDIR /workspace

# Copy the environment file
COPY ogc2026/ogc2026_env.yml /tmp/ogc2026_env.yml

# Create the conda environment
RUN conda env create -f /tmp/ogc2026_env.yml && conda clean -a

# Ensure that the conda environment is automatically activated
RUN echo "conda activate ogc2026" >> ~/.bashrc
ENV PATH=/opt/conda/envs/ogc2026/bin:$PATH

# Default command to start a bash shell
CMD ["/bin/bash"]
