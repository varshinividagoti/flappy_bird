# Dockerfile - pygame + Xvfb + x11vnc + noVNC
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /app

# install system deps for pygame + Xvfb + x11vnc
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libsdl2-2.0-0 libsdl2-image-2.0-0 libsdl2-mixer-2.0-0 libsdl2-ttf-2.0-0 \
    libportmidi0 libfreetype6 libjpeg62-turbo libsm6 libxrender1 libx11-6 \
    x11vnc xvfb supervisor wget git python3-opengl \
  && rm -rf /var/lib/apt/lists/*

# copy requirements and install python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy app
COPY . .

# install noVNC (web VNC client) and websockify
RUN git clone https://github.com/novnc/noVNC.git /opt/noVNC \
 && git clone https://github.com/novnc/websockify /opt/noVNC/utils/websockify \
 && ln -s /opt/noVNC/vnc.html /opt/noVNC/index.html

# create a folder for DB persistence
RUN mkdir -p /data
ENV DB_PATH=/data/users.db

# add start script & make it executable
COPY start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 6080 5900

CMD ["/start.sh"]
