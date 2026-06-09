FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    git cmake make gcc g++ libboost-all-dev libssl-dev \
    libbz2-dev libreadline-dev libncurses-dev \
    mariadb-server libmariadb-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /opt/azerothcore
COPY . .

RUN mkdir build && cd build && \
    cmake .. -DCMAKE_INSTALL_PREFIX=/opt/azerothcore && \
    make -j$(nproc) && make install

EXPOSE 3724 8085
CMD ["/opt/azerothcore/bin/authserver && exec worldserver"]
