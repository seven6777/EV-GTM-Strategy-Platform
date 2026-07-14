# EV GTM Strategy Platform MVP

## Setup

```bash
cd 03_Code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the Streamlit app

```bash
streamlit run app.py
```

## Run the deterministic end-to-end demo

```bash
python run_demo.py
```

## Run tests

From the project root:

```bash
PYTHONPATH=03_Code python -m unittest discover -s 03_Code/tests -v
```

The MVP reads the frozen Excel files in `02_Data` without modifying them. Scoring and rule parameters are stored in `03_Code/config`.

