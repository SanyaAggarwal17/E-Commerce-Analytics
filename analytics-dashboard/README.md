# Analytics Dashboard (React + Vite)

- Tailwind CSS for styling
- Fetches `dashboard/data.json` from your S3-hosted static assets

Build and deploy:

1. Install dependencies
2. Build Vite
3. Upload `dist/` to the bucket root

Ensure `dashboard/data.json` is an actual JSON object at:

- `s3://your-analytics-bucket-name/dashboard/data.json`
