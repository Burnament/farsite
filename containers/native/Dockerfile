# Public research fork, not the latest official FARSITE distribution.
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git g++ make ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /build
COPY automation/build_native.py /build/automation/build_native.py
COPY patches/farsite-portability.patch /build/patches/farsite-portability.patch
RUN python automation/build_native.py --destination /opt/farsite --compiler /usr/bin/g++ --jobs 2
RUN useradd --uid 10001 --create-home runner && mkdir /work && chown runner:runner /work
USER runner
WORKDIR /work
ENTRYPOINT ["/opt/farsite/src/TestFARSITE"]
