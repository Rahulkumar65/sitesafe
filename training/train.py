"""Fine-tune YOLO on a PPE dataset (helmet / no_helmet)."""
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
model.train(data="construction-ppe.yaml", epochs=50, imgsz=640, batch=16)
metrics = model.val()
print("mAP50:", metrics.box.map50)
