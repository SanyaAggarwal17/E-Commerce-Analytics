# E-Commerce Hot Products Analytics Platform — Local Runbook

## Vite React initialization

cd e:/project/analytics-dashboard
npm install
npm run dev

## Install Tailwind/PostCSS/Autoprefixer/Lucide (single commands)

cd e:/project/analytics-dashboard
npm install -D tailwindcss postcss autoprefixer lucide-react
npm install lucide-react

## Run data pipeline locally

python e:/project/pyspark-data-pipeline/local_mock_generator.py
python e:/project/pyspark-data-pipeline/etl_job.py --transactions-path e:/project/transactions.json --parquet-output-dir e:/project/pyspark-data-pipeline/processed-data --data-json-output e:/project/analytics-dashboard/public/data.json

## Start frontend dev server

cd e:/project/analytics-dashboard
npm run dev
