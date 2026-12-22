#!/bin/bash
# Step 2 of 3: renders the app's screens. From the repository root:
#   bash site/tools/app_screens/render.sh SHOTS "en_dark en_light ..." ["1 2 3 4"]
# One Flutter run, with a worker for each part of each look. The small starter files go in app/build, which git ignores.
export SHOTS=$1; cd "$(dirname "$0")/../../../app" || exit 1
D=build/site_shots; mkdir -p $D; rm -f $D/*_test.dart
for look in $2; do for part in ${3:-1 2 3 4}; do
  printf "import '../../tool/screenshots/site_screens_test.dart';\nvoid main() => render('%s', '%s', '%s');\n" "${look%_*}" "${look#*_}" "$part" > "$D/${look}_${part}_test.dart"
done; done
flutter test --no-pub -j 6 --timeout 4m --reporter expanded $D > "$SHOTS/log.txt" 2>&1
tail -1 "$SHOTS/log.txt" | cut -c1-200
