# The screens on the 3D phone

Every screen in `site/assets/app` is drawn by the real Flutter app, with answers from the real backend and model v3.
To make them again after the app changes, run these from the repository root (Git Bash). `SHOTS` is any empty folder outside the repository.

1. **Answers.** Runs the backend on this computer with a throwaway database and no keys, and screens the two sample photos:

   ```
   PYTHONIOENCODING=utf-8 backend/.venv/Scripts/python.exe site/tools/app_screens/make_fixtures.py SHOTS PHOTO_A PHOTO_B site/assets/img/night.webp
   ```

2. **Pictures.** Draws every screen in three languages and both themes with `app/tool/screenshots/site_screens_test.dart`:

   ```
   bash site/tools/app_screens/render.sh SHOTS "en_dark en_light ms_dark ms_light zh_dark zh_light"
   ```

   This also saves the doctor's PDFs. Save page 1 of each as `report_A_1.png` and `report_B_1.png` (2000 pixels wide) in `SHOTS`.

3. **Website files.** Shrinks the pictures and writes `screens.json`, which holds the position of every button:

   ```
   backend/.venv/Scripts/python.exe site/tools/app_screens/pack.py SHOTS
   ```

Photo A and Photo B are from the SCIN dataset (Ward et al., 2024). The description in Photo A's result was written by Claude
in an earlier real screening. Photo B has none, so its result shows no description, as the app does when Claude can't be reached.
