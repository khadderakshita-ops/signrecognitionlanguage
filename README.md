# ISL Bridge

This repository is a Diploma Computer Engineering demo of an Indian Sign Language web app. Version 1 includes the 10-page interface, Flask APIs, and a SQLite database. A trained recognition model is not connected yet.

The recognition page can open the webcam. Demo Mode lets a presenter pick a labelled ISL sign, speak it, add it to a sentence list, and save it to history. Those Demo Mode results are placeholders. They are not machine learning predictions.

## Run in Visual Studio Code

1. Open Visual Studio Code.
2. Choose **File > Open Folder** and open this repository.
3. Open **Terminal > New Terminal**.
4. Create a virtual environment.

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

5. Install the small dependency set.

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

6. Create the SQLite database.

```bash
python database/init_db.py
```

7. Start Flask.

```bash
python app.py
```

8. Open Chrome and go to `http://127.0.0.1:5000`.

## Demo accounts

Demo user:

- Email: `demo@isl.local`
- Password: `Demo@ISL2026`

Admin:

- Username: `admin`
- Password: `Admin@ISL2026`

Change these passwords before any shared deployment.

## Demo walkthrough

1. Log in with the demo user.
2. Open **Recognize**.
3. Press **Start** and allow the camera if you want the live preview.
4. Choose an ISL sign and press **Use selected sign**.
5. Press **Speak**, **Add to sentence**, or **Save to history**.
6. Open **History** to review or delete saved rows.
7. Open **Admin**, log in, and review users, stats, and the sign catalog.

## Tests

```bash
python -m pytest -q
```

## Language note

Learning cards are labelled Indian Sign Language. This project does not label ASL or another sign language as ISL.
