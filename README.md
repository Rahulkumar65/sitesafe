# SiteSafe: real-time helmet detection

Watches a construction-site video and raises an alert when a worker has no helmet.

    video -> Python detector (YOLO) -> Kafka -> NestJS alert service -> React dashboard

## Run
1. `pip install ultralytics pillow`
2. `python training/train.py` (a GPU helps; Google Colab works)
3. Copy the trained `best.pt` (path is printed by training) to `data/best.pt`
4. Put a test video at `data/site.mp4`
5. `docker compose up --build`
6. Open http://localhost:5173

To clean your own annotated data: `python training/clean_data.py <dataset_dir> <num_classes>`
(annotate with CVAT or Label Studio and export in YOLO format).

## Limitations
Alerts are kept in memory, one camera per detector, no login.

## Results
Add your own mAP50 and FPS here after training.
