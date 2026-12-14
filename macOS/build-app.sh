#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -x ../.tools/jdk/Contents/Home/bin/java ]; then
    export JAVA_HOME="$PWD/../.tools/jdk/Contents/Home"
elif [ -z "${JAVA_HOME:-}" ]; then
    JAVA_HOME=$(/usr/libexec/java_home -v 21)
    export JAVA_HOME
fi
../lab test
engine=".build/Engine"
mkdir -p "$engine" .build/AppIcon.iconset
if [ ! -x "$engine/runtime/bin/java" ]; then
    "$JAVA_HOME/bin/jlink" --add-modules java.base --no-header-files --no-man-pages \
        --strip-debug --compress=zip-6 --output "$engine/runtime"
fi
cp ../.tools/repository/org/cloudbus/cloudsim/cloudsim/7.0.1/cloudsim-7.0.1.jar "$engine/cloudsim.jar"
cp ../.tools/cloudsim-7.0.1/documentation/src/main/resources/license.txt "$engine/CloudSim-LICENSE.txt"
"$JAVA_HOME/bin/jar" --create --file "$engine/lab.jar" -C ../target/classes lab12
swift test
swift build -c release
swiftc -parse-as-library Tools/Icon.swift -o .build/icon-writer
.build/icon-writer
app="../CloudSim Lab.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp Tools/Info.plist "$app/Contents/Info.plist"
cp .build/release/CloudSimLab "$app/Contents/MacOS/"
iconutil -c icns .build/AppIcon.iconset -o "$app/Contents/Resources/AppIcon.icns"
ditto "$engine" "$app/Contents/Resources/Engine"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
echo "Built CloudSim Lab.app"
