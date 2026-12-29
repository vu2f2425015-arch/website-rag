"""Send the app folder to Vespa and wait until it is ready."""
import io
import time
import zipfile
from pathlib import Path

import httpx

buffer = io.BytesIO()
with zipfile.ZipFile(buffer, "w") as z:
    for path in Path("app").rglob("*"):
        if path.is_file():
            z.write(path, path.relative_to("app").as_posix())

r = httpx.post(
    "http://localhost:19071/application/v2/tenant/default/prepareandactivate",
    content=buffer.getvalue(),
    headers={"Content-Type": "application/zip"},
    timeout=1800,
)
print(r.status_code, r.text)
r.raise_for_status()

print("Waiting for Vespa (the model download can take a while)...")
for _ in range(360):
    try:
        if httpx.get("http://localhost:8080/ApplicationStatus").status_code == 200:
            print("Vespa is ready.")
            break
    except httpx.HTTPError:
        pass
    time.sleep(5)
else:
    print("Still not ready. Check: docker logs vespa")
