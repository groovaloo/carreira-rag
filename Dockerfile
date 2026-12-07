FROM python:3.12-slim
WORKDIR /app
RUN useradd --create-home app
# torch só CPU (imagem mais pequena)
COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r requirements.txt
COPY rag ./rag
COPY examples ./examples
ENV RAG_DB=/data/chroma_db HF_HOME=/data/hf
RUN mkdir -p /data && chown -R app:app /data /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "rag.api:app", "--host", "0.0.0.0", "--port", "8000"]
