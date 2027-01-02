# Portainer: run a first container and a stack from the browser

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/apps-and-tools/portainer/first-container-and-stack
```

Companion files for the tutorial "Portainer Tutorial: Manage Docker in Your Browser, Step by Step". Kettle Ridge is a made-up company and all data is made up.

Anyone who can open Portainer can control every container on the machine. Keep it on your own network and use a strong password.

## What is in this folder

- `steps/install-docker-ubuntu.sh`: the Docker Engine install commands shown in the film.
- `steps/run-portainer.sh`: the commands that start Portainer.
- `steps/remove-portainer.sh`: the commands that remove Portainer and its settings.
- `configs/compose.yml`: the stack with a small local AI model.

## Versions in the film

Ubuntu 24.04.4 LTS in a VM (4 CPU cores, 8 GB memory, no graphics card), Docker Engine 29.10.2, Docker Compose plugin 5.8.1, Portainer CE 2.45.6 LTS, Firefox 162.0.2, `nginx:1.30.9-alpine`, `ollama/ollama:0.40.26`, model `qwen3:0.6b`.

Downloads to expect: the Ollama image is about 8.7 GB and the model about 522 MB.

## Steps, in film order

### 1. Install Docker Engine

Skip this if `docker version` already shows a client and a server. Otherwise run the commands in `steps/install-docker-ubuntu.sh`, one block at a time. Docker changes this page now and then, so check [the current one](https://docs.docker.com/engine/install/ubuntu).

Log out and back in once, then check:

```bash
docker version
```

You should see a client and a server.

### 2. Install Portainer, pinned

```bash
docker run --rm hello-world
docker volume create portainer_data
docker run -d --name portainer --restart=always -p 127.0.0.1:9443:9443 -v /var/run/docker.sock:/var/run/docker.sock -v portainer_data:/data portainer/portainer-ce:2.45.6
docker ps
```

- `-d` runs it in the background; `--restart=always` starts it again after a reboot.
- `127.0.0.1:9443:9443` is the web page over HTTPS, open to this machine only. To reach it from another computer on your home network, leave out `127.0.0.1:` and keep a firewall in front.
- The official docs also open port 8000. It is only for remote Edge agents, so it is left out.
- The Docker socket line is what gives Portainer control of Docker. The volume keeps its data.

### 3. First login and the setup token

```bash
docker logs portainer 2>&1 | grep setup_token
```

The token is a secret. Do not share it or show it.

1. Open `https://localhost:9443`.
2. The browser warns about the certificate Portainer made for itself. On your own machine that is expected: **Advanced**, then **Proceed to localhost**.
3. Finish this screen within five minutes, or Portainer locks it and you restart the container to try again (from the release notes; the film does not trigger it).
4. Username `admin`, a password of at least 12 characters (use a password manager), paste the token, **Create user**.
5. Leave **Edge Compute** off and continue, then **Get Started**.

### 4. Dark theme and a tour

1. Click your name at the top right, then **My account**, and pick **Dark Theme**.
2. On **Home**, click the environment **local**.
3. The dashboard counts stacks, containers, images, volumes and networks. **App Templates** holds ready-made setups.
4. **Containers** already shows `portainer`. Do not stop it: it serves the page you are using.

### 5. Your first container

1. **Containers**, **Add container**. Name `kr-shop-page`, image `nginx:1.30.9-alpine`.
2. Publish a new network port: host `8081`, container `80`. Deploy the container.
3. Open `http://localhost:8081`. You should see the nginx welcome page.
4. Each container has icons for logs, inspect, stats and console. Open **Logs**, turn on auto refresh and reload the web page a few times.
5. Open **Console**, pick `sh` (the Alpine image has no bash), **Connect**, and run:

```bash
echo '<h1>Kettle Ridge stock page</h1>' > /usr/share/nginx/html/index.html
cat /usr/share/nginx/html/index.html
```

6. Reload the web page: your heading shows.
7. Open the container and click **Recreate**. Reload again: the heading is gone. Changes made inside a container do not survive a recreate. Data that must survive goes in a volume.

### 6. Images and volumes

**Images** lists what Docker has downloaded and its size. **Volumes** is where data lives outside containers, including `portainer_data`.

### 7. A stack with a local AI model

1. **Stacks**, **Add stack**. Name `kettle-ridge-ai`, **Web editor**, paste `configs/compose.yml`, deploy. The first deploy takes a while because the image is large.
2. Open `kr-ollama`, **Console**, `bash`, **Connect**, and download the model:

```bash
ollama pull qwen3:0.6b
```

3. Open **Stats** for the same container in a second browser window beside the console.
4. Ask the model for a product line and watch CPU and memory:

```bash
ollama run qwen3:0.6b --think=false "Write one sentence for a product card: Trail Kettle 1L, boils water in 3 minutes, 34 dollars."
```

Read what it writes: it is a very small model. In the film the answer left out the price. Yours will differ.

5. In **Volumes** the model volume is listed as `kettle-ridge-ai_ollama_models`, because Compose puts the stack name in front.

### 8. Change a setting and update

1. **Stacks**, `kettle-ridge-ai`, **Editor**. Change `OLLAMA_KEEP_ALIVE` from `"5m"` to `"30m"`.
2. **Update the stack** and confirm. Leave re-pull off.
3. Portainer recreates the container. In its console, check the model is still there:

```bash
ollama list
```

It is, because it lives in the volume. To move to a newer version, read the release notes, change the image tag in the same editor and update.

### 9. Clean up

1. **Stacks**: tick `kettle-ridge-ai`, **Remove**.
2. **Containers**: tick `kr-shop-page`, **Remove**, and confirm.
3. **Volumes**: tick `kettle-ridge-ai_ollama_models`, **Remove**. This deletes the model for good.
4. **Images**: on the **Id** column open the filter, choose **Unused**, select all and remove.

Portainer itself stays. To remove it later, run `steps/remove-portainer.sh`:

```bash
docker rm -f portainer
docker volume rm portainer_data
```

In the film the dashboard ends at 0 stacks, 1 container, 1 image, 1 volume and 3 networks.

## Links

- [Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu)
- [Portainer documentation](https://docs.portainer.io)
