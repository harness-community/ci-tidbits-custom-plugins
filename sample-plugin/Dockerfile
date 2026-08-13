# A plugin is any container with an ENTRYPOINT.
# Build: docker build -t <your-docker-user>/ci-tidbit-custom-plugin:1.0 .
# Test:  docker run --rm -e PLUGIN_GREETING="hi" -e PLUGIN_REPO_PATH="/data" \
#          -v "$PWD":/data <your-docker-user>/ci-tidbit-custom-plugin:1.0
FROM alpine:3.20

RUN apk add --no-cache bash coreutils findutils git

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
