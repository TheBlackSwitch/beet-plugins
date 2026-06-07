setlocal

if not exist .venv (
    py -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

cd plugins

echo:

for /d %%D in (*) do (
    cd /d "%%D"
    

    echo ===== Building: %%D =====
    echo:
    beet --log debug

    cd ..
    echo:
)

echo ===== FINISHED =====

cd ..

python done_sound.py


