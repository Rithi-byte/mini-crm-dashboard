# Mini CRM Dashboard

Mini CRM Dashboard is a Flask CRM app inspired by Sidewave's fluid 3D motion and "order in flux" visual direction. It tracks leads, pipeline stages, account values, follow-ups, and CRM actions with a kinetic dashboard UI.

## Features

- Login/register with per-user CRM data
- Add deals with company, contact, stage, value, next follow-up, priority, and note
- Advance, reset, and delete deals
- Pipeline stats for stages, hot accounts, won value, and total pipeline
- Sidewave-inspired 3D motion hero using Three.js

## Run Locally

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5191/`.
