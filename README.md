# MLOps Technical Assessment

## Local Run
```bash
pip install -r requirements.txt
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker Run
```bash
docker build -t mlops-task .
docker run --rm mlops-task
```

## Reproducibility
- Config driven execution
- Fixed random seed
- Deterministic signal generation

## Outputs
- metrics.json
- run.log
