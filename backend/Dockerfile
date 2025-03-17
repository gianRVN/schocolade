FROM debian:12.1

ENV PYTHONDONTWRITEBYTECODE=1

RUN apt update --fix-missing
RUN apt install libgdal-dev gdal-bin g++ osmium-tool osmctools python3-poetry python3-dev -y --no-install-recommends

WORKDIR /opt

COPY ./poetry.* ./
COPY ./pyproject.toml ./
RUN poetry install


COPY ./ ./

ENTRYPOINT ["poetry", "run", "server"]
