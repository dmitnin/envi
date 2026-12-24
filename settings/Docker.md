# Docker #

Used by `setup/test_in_docker.sh`, which tests envi's install in fresh containers.

## Install (Ubuntu/Debian) ##

1) Install Docker Engine, see https://docs.docker.com/engine/install/ubuntu/

* Option A: the quick install script

```bash
curl -fsSL https://get.docker.com | sudo sh
```

* Option B: from .deb packages, e.g. offline

Download the packages from https://download.docker.com/linux/ubuntu/dists/: pick
the Ubuntu/Debian version, then browse to `pool/stable/amd64/` and download these
.deb files, of matching versions:

```
containerd.io_<version>_amd64.deb
docker-ce_<version>_amd64.deb
docker-ce-cli_<version>_amd64.deb
docker-buildx-plugin_<version>_amd64.deb
docker-compose-plugin_<version>_amd64.deb
```

Then install them all at once:

```bash
sudo dpkg -i ./containerd.io_*.deb \
             ./docker-ce-cli_*.deb \
             ./docker-ce_*.deb \
             ./docker-buildx-plugin_*.deb \
             ./docker-compose-plugin_*.deb
```

2) Add your user to the docker group, to run docker without sudo:

```bash
sudo usermod -aG docker $USER
```

Then log out and back in, or run `newgrp docker`.

3) Enable and start the Docker service:

```bash
sudo systemctl enable --now docker
```

4) Optionally, install the Docker Compose plugin:

```bash
sudo apt install docker-compose-plugin
```

5) Verify the installation:

```bash
docker run hello-world
```
