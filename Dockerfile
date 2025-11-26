# Use a base image with Python3.9 and Nodejs20 slim version
FROM nikolaik/python-nodejs:python3.9-nodejs20-slim

# Install Debian software needed by MetaGPT and clean up in one RUN command to reduce image size
RUN apt update &&\
    apt install -y libgomp1 git chromium fonts-ipafont-gothic fonts-wqy-zenhei fonts-thai-tlwg fonts-freefont-ttf libxss1 --no-install-recommends file &&\
    apt clean && rm -rf /var/lib/apt/lists/*

# Install Mermaid CLI globally
ENV CHROME_BIN="/usr/bin/chromium" \
    puppeteer_config="/app/metagpt/config/puppeteer-config.json"\
    PUPPETEER_SKIP_CHROMIUM_DOWNLOAD="true"
RUN npm install -g @mermaid-js/mermaid-cli &&\
    npm cache clean --force

WORKDIR /app

# Copy source code
COPY . /app

WORKDIR /app/MetaGPT

RUN pip install --no-cache-dir -r otel_reqs.txt && \
    pip install --no-cache-dir -e . && \
    pip install quart==0.20.0 transformers && \
    chmod +x run_app.sh

# RUN touch /app/export_common_env.sh

EXPOSE 8990

CMD ["/bin/bash", "-lc", "quart run --host 0.0.0.0 --port 8990"]
# CMD ["/bin/bash", "-lc", "./run_app.sh"]

