#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NODE_VERSION="${NODE_VERSION:-26.15.0}"
NODE_DIR="${HOME}/.cache/smartbiz-node-${NODE_VERSION}"

python -m pip install -r "${ROOT_DIR}/backend/requirements.txt"

if [[ ! -x "${NODE_DIR}/bin/npm" ]]; then
    mkdir -p "${NODE_DIR}" "${HOME}/.cache"
    archive="node-v${NODE_VERSION}-linux-x64.tar.xz"
    download_dir="$(mktemp -d)"
    trap 'rm -rf "${download_dir}"' EXIT
    curl --fail --silent --show-error --location \
        "https://nodejs.org/dist/v${NODE_VERSION}/${archive}" \
        --output "${download_dir}/${archive}"
    curl --fail --silent --show-error --location \
        "https://nodejs.org/dist/v${NODE_VERSION}/SHASUMS256.txt" \
        --output "${download_dir}/SHASUMS256.txt"
    (
        cd "${download_dir}"
        grep "  ${archive}$" SHASUMS256.txt | sha256sum --check --status
    )
    tar -xJf "${download_dir}/${archive}" \
        --strip-components=1 \
        --directory="${NODE_DIR}"
fi

export PATH="${NODE_DIR}/bin:${PATH}"
node --version
npm --version

(
    cd "${ROOT_DIR}/frontend"
    npm ci
    npm run build
)

(
    cd "${ROOT_DIR}/backend"
    python manage.py collectstatic --no-input
    python manage.py migrate --noinput
)
