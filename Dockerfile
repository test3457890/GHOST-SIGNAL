FROM python:3.12-slim
WORKDIR /app
COPY ghost_signal/ ghost_signal/
COPY firmware/ firmware/
COPY web/ web/
USER 65534:65534
ENTRYPOINT ["python","-m","ghost_signal"]
