# A plugin is any container with an ENTRYPOINT.
# Harness docs: write the script in any language, bake it into an image, then
# run it with a Plugin step. settings keys become PLUGIN_* env vars.
#
# Build: docker build -t <your-docker-user>/ci-tidbit-custom-plugin:1.0 .
# Test:  docker run --rm \
#          -e PLUGIN_OPERATION=add \
#          -e PLUGIN_VALUES="2,3,5" \
#          -e DRONE_OUTPUT=/tmp/output.env \
#          <your-docker-user>/ci-tidbit-custom-plugin:1.0
FROM python:3.12-alpine

COPY entrypoint.py /usr/local/bin/entrypoint.py
RUN chmod +x /usr/local/bin/entrypoint.py

ENTRYPOINT ["python3", "/usr/local/bin/entrypoint.py"]
