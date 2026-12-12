# tools — تنزيل الباقي من درايف

```bash
# مرة وحدة
pip install -U gdown

# شوف كل شي مع الـ Drive IDs
./fetch_from_drive.sh --list

# نزّل عنصر معيّن (مثال: الفيديو الأصلي لـ OverSimplified Part 1)
./fetch_from_drive.sh youtube-ww2-p1

# نزّل كل الملفات الثقيلة (~1.3 GB) — فيديوهات + zips
DEST=~/video-engine-media ./fetch_from_drive.sh --all

# مجلدات كاملة (يحتاج rclone)
./fetch_from_drive.sh --folders
```

- `fetch_from_drive.sh` — قائمة الـ IDs الجاهزة (فيديوهات يوتيوب، رندرات WWI، حزم المحرك، مصادر Escobar/Titan).
- `../drive-index.json` — فهرس المجلدات بالـ ID + عدد الملفات، آلي القراءة.
- `../MANIFEST.md` — نفس الشي بشكل جداول مقروءة، مع سبب استثناء كل ملف.
