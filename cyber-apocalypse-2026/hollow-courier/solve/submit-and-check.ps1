git clone http://htb_developer:HTBDeveloperPassword@154.57.164.67:30703/git/core_application.git hollow_courier_core
cd hollow_courier_core
git checkout -b developer origin/developer
git apply ..\hollow-courier.patch
python -m pytest tests -q
git add checkpoint/app/__init__.py checkpoint/app/db.py checkpoint/tests/test_gate.py
git commit -m "Trust only the perimeter proxy hop"
git push origin developer
curl.exe -s http://154.57.164.67:30703/flag
