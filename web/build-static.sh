set -euo pipefail
cd "$(dirname "$0")"

node -e 'if (process.versions.node.split(".")[0] !== "24") throw Error("Node.js 24 required")'
export RUSTUP_TOOLCHAIN=1.90.0
export CARGO_PROFILE_RELEASE_STRIP=symbols
export STRUCTURA_STATIC=1 NEXT_TELEMETRY_DISABLED=1

if ! command -v rustup >/dev/null; then
  case "$(uname -sm)" in
    "Linux x86_64") hash=dd881cd289f588cae10e098b675fe77e2dc66cba7246a2ef2381f33a0f363c13 ;;
    "Linux aarch64") hash=62688ed6e38d7331725d3d7d6029811188350be85d74f07f6edf22929a8a9125 ;;
    *) echo "Install rustup before building on this platform." >&2; exit 1 ;;
  esac
  tools=$(mktemp -d)
  export CARGO_HOME="$tools/cargo" RUSTUP_HOME="$tools/rustup"
  export PATH="$CARGO_HOME/bin:$PATH"
  curl --fail --silent --show-error --retry 3 --proto '=https' \
    "https://static.rust-lang.org/rustup/archive/1.29.4/$(uname -m)-unknown-linux-gnu/rustup-init" \
    -o "$tools/rustup-init"
  printf '%s  %s\n' "$hash" "$tools/rustup-init" | sha256sum --check
  chmod +x "$tools/rustup-init"
  "$tools/rustup-init" -y --no-modify-path --profile minimal --default-toolchain none
fi

rustup toolchain install "$RUSTUP_TOOLCHAIN" --profile minimal --target wasm32-unknown-unknown --no-self-update
export CARGO_ENCODED_RUSTFLAGS="--remap-path-prefix=${CARGO_HOME:-$HOME/.cargo}=/cargo"
rustc --version
node --version
npm run build
test -s out/index.html
for asset in worker.mjs solve.mjs structura.wasm; do
  node -e 'const read = require("node:fs").readFileSync; if (!read(process.argv[1]).equals(read(process.argv[2]))) throw Error(process.argv[1])' "public/$asset" "out/$asset"
done
