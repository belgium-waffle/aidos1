# Aidos on the official vLLM 0.21.0 image: no local Python or CUDA setup needed.
#
#   docker build -t aidos aidos-vllm
#   docker run --gpus all -v ~/.cache/huggingface:/root/.cache/huggingface aidos \
#       aidos verify --model Qwen/Qwen2.5-7B-Instruct --bundle bundles/qwen2.5-7b-instruct
#
# Serving: see the README section "Docker".
FROM vllm/vllm-openai:v0.21.0

COPY . /opt/aidos-vllm
WORKDIR /opt/aidos-vllm
# vLLM, torch and transformers come from the base image; only the BM25 extras are added
RUN pip install --no-cache-dir bm25s PyStemmer \
 && pip install --no-cache-dir --no-deps -e . \
 && aidos info

# the base image starts the OpenAI server; clear it so any command (aidos, vllm serve, python) can be run
ENTRYPOINT []
CMD ["aidos", "info"]
