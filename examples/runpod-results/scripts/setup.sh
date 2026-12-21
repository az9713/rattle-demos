set -ex
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -yq git curl ca-certificates build-essential python3 zstd unzip xz-utils time procps
git clone -q https://github.com/anthropics/rattle.git /r/rattle
cd /r/rattle && git checkout -q 3237c1496bb7566637d2bacf51c67d8c984d4e56 && git rev-parse HEAD
curl -fsSL https://sh.rustup.rs | sh -s -- -y --default-toolchain none
curl -fsSL -o /usr/local/bin/bazel https://github.com/bazelbuild/bazelisk/releases/download/v1.25.0/bazelisk-linux-amd64 && chmod +x /usr/local/bin/bazel
echo SETUP_DONE
