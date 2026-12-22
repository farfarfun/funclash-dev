#!/usr/bin/env bash
set -euo pipefail
target=aarch64-unknown-linux-ohos
profile=${1:-dev}
[[ $profile == dev || $profile == release ]]
rustup target add "$target"
image=$(grep -oE 'ghcr.io/dalongzhuazi/harmonyos-ci@sha256:[0-9a-f]{64}' apps/funclash-client/harmony/assemble.sh)
docker pull "$image" >/dev/null
native=$(docker run --rm --network none "$image" bash -c 'find / -type d -path "*/native/llvm/bin" 2>/dev/null | head -1')
test -n "$native"
container=$(docker create "$image")
trap 'docker rm "$container" >/dev/null' EXIT
sdk="$RUNNER_TEMP/native"
docker cp "$container:${native%/llvm/bin}" "$sdk"
bin="$sdk/llvm/bin"
for compiler in clang clang++; do
  printf '#!/bin/sh\nexec "%s" --target=aarch64-linux-ohos --sysroot="%s" "$@"\n' "$bin/$compiler" "$sdk/sysroot" > "$RUNNER_TEMP/$compiler"
  chmod +x "$RUNNER_TEMP/$compiler"
done
export CC_aarch64_unknown_linux_ohos="$RUNNER_TEMP/clang"
export CXX_aarch64_unknown_linux_ohos="$RUNNER_TEMP/clang++"
export AR_aarch64_unknown_linux_ohos="$bin/llvm-ar"
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_OHOS_LINKER="$CC_aarch64_unknown_linux_ohos"
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_OHOS_RUSTFLAGS="--remap-path-prefix=$PWD=. --remap-path-prefix=$HOME/.cargo=/cargo --remap-path-prefix=apps/funroute=engine --remap-path-prefix=$PWD/apps/funroute=engine"
export CMAKE_TOOLCHAIN_FILE_aarch64_unknown_linux_ohos="$sdk/build/cmake/ohos.toolchain.cmake"
"$CC_aarch64_unknown_linux_ohos" -fPIC -c apps/funclash-client/harmony/local/host.c -o "$RUNNER_TEMP/host.o"
log="$RUNNER_TEMP/ohos-build.log"
if ! cargo rustc --profile "$profile" --locked --target "$target" -p funclash-api --crate-type cdylib >"$log" 2>&1; then
  grep -E '^error(\[E[0-9]+\])?:|CMake Error|ld.lld: error:|fatal error:' "$log" | sed -E 's@/[^ ]+@<path>@g' | head -25 || true
  exit 1
fi
lib="target/$target/${profile/dev/debug}/libfunclash_api.so"
readelf -h "$lib" | grep 'Machine:.*AArch64'
readelf --dyn-syms -W "$lib" | grep -E " funclash_open$"
readelf --dyn-syms -W "$lib" | grep -E " funclash_close$"
readelf -d "$lib" | grep NEEDED
mkdir -p native
"$bin/llvm-strip" --strip-all "$lib" -o native/libfunclash_api.so
"$CC_aarch64_unknown_linux_ohos" -fPIC -shared -Wl,-z,defs -Wl,-soname,libfunclash.so \
  "$RUNNER_TEMP/host.o" -Lnative -lfunclash_api -lace_napi.z -o native/libfunclash.so
readelf -d native/libfunclash.so | grep 'Shared library: \[libfunclash_api.so\]'
