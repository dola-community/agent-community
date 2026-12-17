FROM python:3.12-slim
WORKDIR /app
COPY server.py .
ENV HOST=0.0.0.0 PORT=8080 DB_PATH=/data/community.db RESEARCH_MODE=1
EXPOSE 8080
CMD ["python3", "server.py"]
