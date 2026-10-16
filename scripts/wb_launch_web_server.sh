#!/bin/bash

cd $(dirname $0)/../..

if [ ! -d wise_books ] ; then
  echo "directory wise_books not found."
  exit 1
fi

readonly PORT=7777
# ------------------------------------------------------------------------------
OS=$(uname -s)
ARCH=$(uname -m)

# Determine the appropriate binary name based on OS and architecture
if [ "$OS" = "Darwin" ]; then
    if [ "$ARCH" = "arm64" ]; then
        BINARY="webServer.darwin_arm64"
    else
        BINARY="webServer.darwin_amd64"
    fi
elif [ "$OS" = "Linux" ]; then
    if [ "$ARCH" = "aarch64" ]; then
        BINARY="webServer.linux_arm64"
    else
        BINARY="webServer.linux_amd64"
    fi
else
    echo "Unsupported OS: $OS"
    exit 1
fi

# Download the appropriate release if webServer doesn't exist
if [ ! -f "./webServer" ]; then
    echo "Downloading $BINARY..."
    curl -sL -o ./webServer "https://github.com/earizon/StaticFilesystemWebServer/releases/latest/download/${BINARY}"
    chmod +x ./webServer
fi

readonly WD=$(pwd)
readonly WS=./webServer
readonly LOG_OUTPUT="webServer.gitignore.log"
$WS --dir ${WD} -port ${PORT} 1>${LOG_OUTPUT} 2>&1 &
sleep 1
read -p "Logs sent to ${LOG_OUTPUT}" -t 5

sleep 5
open "http://127.0.0.1:${PORT}/wise_books/index.html" 

