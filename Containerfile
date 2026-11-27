FROM docker.io/library/python:3.14 AS build
RUN pip install --no-cache-dir pyodide-build build
RUN pyodide xbuildenv install 314.0.3 && pyodide xbuildenv install-emscripten
COPY . /src
WORKDIR /src
RUN python -m build --sdist -o /dist && pyodide build -o /dist

FROM scratch
COPY --from=build /dist /

# git submodule update --init && podman build . -o dist
