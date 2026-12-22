#!/usr/bin/env bash
set -euo pipefail
export PATH="$ANDROID_HOME/emulator:$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
sudo chmod 666 /dev/kvm
export ANDROID_AVD_HOME="$HOME/.android/avd"
mkdir -p "$ANDROID_AVD_HOME"
image='system-images;android-34;google_apis;x86_64'
sdkmanager "emulator" "$image"
echo no | avdmanager create avd -n test -k "$image"
emulator -list-avds | grep -Fx test
adb start-server
emulator -avd test -no-window -no-audio -no-snapshot -gpu swiftshader -no-boot-anim &
emulator_pid=$!
trap 'adb emu kill || true' EXIT
for attempt in {1..90}; do
  kill -0 "$emulator_pid"
  if [[ $(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r') == 1 ]]; then break; fi
  sleep 2
done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
adb root
timeout 60 adb wait-for-device
adb shell input keyevent 82
app=com.farfarfun.funclash
dir=/data/data/$app/files
launch() {
  adb shell monkey -p "$app" -c android.intent.category.LAUNCHER 1
  sleep 15
  adb shell pidof "$app"
}
adb install -g ./*-x64.apk
launch
adb shell am force-stop "$app"
adb pull "$dir" original
sqlite3 original/database.sqlite <<'SQL'
INSERT INTO profiles(id,type,label,url,extend_type,auto_update_duration_millis,auto_update,selected_map,unfold_set)
VALUES(303,'file','Upgrade','','standard',3600000,0,'{"Route":"DIRECT"}','[]');
PRAGMA wal_checkpoint(TRUNCATE);
SQL
echo 'proxy-groups: [{name: Route, type: select, proxies: [REJECT, DIRECT]}]' > 303.yaml
uid=$(adb shell stat -c %u "$dir/database.sqlite" | tr -d '\r')
adb shell mkdir -p "$dir/profiles"
adb push original/database.sqlite "$dir/database.sqlite"
adb push 303.yaml "$dir/profiles/303.yaml"
adb shell "chown $uid:$uid $dir/database.sqlite $dir/profiles $dir/profiles/303.yaml && restorecon -R $dir"
launch
adb shell am force-stop "$app"
adb install -r next/*-x64.apk
launch
adb exec-out screencap -p > startup.png
pid=$(adb shell pidof "$app" | tr -d '\r')
[[ $pid =~ ^[1-9][0-9]*$ ]]
adb shell input keyevent KEYCODE_HOME
adb shell svc data enable
adb shell svc wifi disable
sleep 5
launch
test "$(adb shell pidof "$app" | tr -d '\r')" = "$pid"
adb shell svc wifi enable
sleep 5
adb shell input keyevent KEYCODE_HOME
sleep 3
adb shell am send-trim-memory "$app" COMPLETE
adb shell "test \$(pidof $app) = $pid && kill -9 $pid"
sleep 2
adb shell pm revoke "$app" android.permission.POST_NOTIFICATIONS
launch
test "$(adb shell pidof "$app" | tr -d '\r')" != "$pid"
adb shell pm grant "$app" android.permission.POST_NOTIFICATIONS
echo 'Resumed after Wi-Fi toggle and relaunched after process loss with notifications revoked'
adb shell am force-stop "$app"
adb pull "$dir" upgraded
cmp 303.yaml upgraded/profiles/303.yaml
test "$(sqlite3 upgraded/database.sqlite "SELECT selected_map FROM profiles WHERE id=303 AND label='Upgrade'")" = '{"Route":"DIRECT"}'
