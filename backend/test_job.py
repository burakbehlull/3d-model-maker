"""Test a complete job with the fixed mesh processor"""

import requests
import json
from pathlib import Path
from PIL import Image
import io

# Create a simple test image
print("Creating test image...")
img = Image.new('RGB', (512, 512), color=(73, 109, 137))
img_bytes = io.BytesIO()
img.save(img_bytes, format='PNG')
img_bytes.seek(0)

# Submit job
print("\nSubmitting job to backend...")
url = "http://127.0.0.1:8000/api/v1/jobs/image-to-3d"

files = {
    'images': ('test.png', img_bytes, 'image/png')
}

data = {
    'prompt': 'Test mesh processing',
    'engine': 'mock',
    'hardware_profile': 'balanced'
}

response = requests.post(url, files=files, data=data)
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.status_code == 200:
    job_id = response.json()['job_id']
    print(f"\nJob ID: {job_id}")
    print("Check job status at: http://127.0.0.1:8000/api/v1/jobs/")
    print(f"Job details: http://127.0.0.1:8000/api/v1/jobs/{job_id}")
