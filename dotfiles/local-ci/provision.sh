#!/bin/bash
# provision.sh: runs as root inside the CI distro, from wsl-ci.sh setup. Safe to run again.
# Matches GitHub's ubuntu-latest: Ubuntu 24.04, Node 24, pnpm through corepack, act pinned.
set -euo pipefail

lanes_dir=${1:-lanes}
user=lane
node_major=24
pnpm_version=10.27.0
act_version=0.2.98
export DEBIAN_FRONTEND=noninteractive

apt-get update -q
apt-get install -y -q ca-certificates curl git gnupg build-essential unzip jq

id "$user" >/dev/null 2>&1 || useradd -m -s /bin/bash "$user"
home=$(getent passwd "$user" | cut -d: -f6)

cat > /etc/wsl.conf <<EOF
[user]
default=$user
[interop]
appendWindowsPath=false
EOF

if [ "$(node --version 2>/dev/null | sed -E 's/^v([0-9]+).*/\1/')" != "$node_major" ]; then
  curl -fsSL "https://deb.nodesource.com/setup_${node_major}.x" | bash -
  apt-get install -y -q nodejs
fi
corepack enable
su - "$user" -c "COREPACK_ENABLE_DOWNLOAD_PROMPT=0 corepack install -g pnpm@$pnpm_version"

if [ ! -x /usr/bin/docker ]; then
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  . /etc/os-release
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $VERSION_CODENAME stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -q
  apt-get install -y -q docker-ce-cli
fi

if [ "$("$home/bin/act" --version 2>/dev/null | awk '{print $NF}')" != "$act_version" ]; then
  tmp=$(mktemp -d)
  base="https://github.com/nektos/act/releases/download/v$act_version"
  curl -fsSL -o "$tmp/act_Linux_x86_64.tar.gz" "$base/act_Linux_x86_64.tar.gz"
  curl -fsSL -o "$tmp/checksums.txt" "$base/checksums.txt"
  (cd "$tmp" && grep ' act_Linux_x86_64.tar.gz$' checksums.txt | sha256sum -c -)
  install -d -o "$user" -g "$user" "$home/bin"
  tar -xzf "$tmp/act_Linux_x86_64.tar.gz" -C "$home/bin" act
  chown "$user:$user" "$home/bin/act"
  rm -rf "$tmp"
fi

[ -f "$home/.actrc" ] || echo '-P ubuntu-latest=catthehacker/ubuntu:act-latest' > "$home/.actrc"
install -d -o "$user" -g "$user" "$home/$lanes_dir"
chown "$user:$user" "$home/.actrc"
