import json
import time
from pathlib import Path

import numpy as np
import onnxruntime
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from ants_bees.dataset import DatasetManager as ABDataManager

EXPECTED_ONNX = [
    "lenet-5.mnist.onnx",
    "lenet-5.mnist.modern.onnx",
    "lenet-5.ab.onnx",
    "lenet-5.ab.modern.onnx",
    "alexnet.onnx",
    "mobilenetv3.onnx",
]

CHART_COLORS = {
    "lenet-5.mnist": "#4a90d9",
    "lenet-5.mnist.modern": "#e67e22",
    "lenet-5.ab": "#2ecc71",
    "lenet-5.ab.modern": "#f39c12",
    "alexnet": "#e74c3c",
    "mobilenetv3": "#9b59b6",
}

MNIST_DESC = (
    "70,000 grayscale images (28\u00d728, padded to 32\u00d732) of handwritten digits, "
    "10 classes (0-9). 60k train / 10k test. Models evaluated on a held-out "
    "validation split (10% of training set)."
)

AB_DESC = (
    "Hymenoptera (Ants & Bees): ~120 training and ~75 validation images per class. "
    "LeNet-5 trained from scratch on grayscale 32\u00d732 input; AlexNet and MobileNetV3-Large "
    "fine-tuned from ImageNet pretrained weights on RGB 224\u00d7224 input."
)


def check_onnx_available(onnx_dir):
    p = Path(onnx_dir)
    if not p.exists():
        return False
    return all((p / f).exists() for f in EXPECTED_ONNX)


def _get_mnist_test_loader(batch_size):
    transform = transforms.Compose([
        transforms.Resize(32),
        transforms.CenterCrop(32),
        transforms.ToTensor(),
    ])
    test_set = datasets.MNIST(
        root=str(Path(__file__).parent / "data" / "mnist"),
        train=False, download=True,
        transform=transform,
    )
    return DataLoader(test_set, batch_size=batch_size, shuffle=False, num_workers=2)


def _get_ab_test_loader(model_type, batch_size):
    dm = ABDataManager()
    dm.init(data_root=str(Path(__file__).parent / "data" / "ants_bees"),
            model_type=model_type,
            val_ratio=0.10, test_ratio=0.10)
    return dm.test_loader(batch_size, num_workers=2)


def classify_onnx(stem):
    if "mnist" in stem:
        return "mnist", None
    if stem == "alexnet":
        return "ants_bees", "alexnet"
    if stem == "mobilenetv3":
        return "ants_bees", "mobilenetv3"
    if "ab" in stem:
        return "ants_bees", "lenet5"
    return None, None


def load_log(log_path):
    try:
        with open(log_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def test_onnx_model(onnx_path, batch_size=128):
    fname = Path(onnx_path).name
    stem = Path(onnx_path).stem
    dataset, model_type = classify_onnx(stem)
    if dataset is None:
        print(f"  Skipping unknown model: {fname}")
        return None

    log = load_log(onnx_path.with_suffix(".log"))

    session = onnxruntime.InferenceSession(
        str(onnx_path), providers=["CPUExecutionProvider"],
    )
    input_name = session.get_inputs()[0].name

    if dataset == "mnist":
        loader = _get_mnist_test_loader(batch_size)
        is_ab = False
    else:
        loader = _get_ab_test_loader(model_type, batch_size)
        is_ab = True

    correct = 0
    total = 0
    batch_times = []

    for images, labels in loader:
        batch_start = time.time()
        outputs = session.run(None, {input_name: images.numpy()})[0]
        batch_times.append(time.time() - batch_start)
        preds = np.argmax(outputs, axis=1)
        correct += int(np.sum(preds == labels.numpy()))
        total += len(labels)

    accuracy = 100.0 * correct / total
    total_infer = sum(batch_times)
    avg_per_img = total_infer / total
    num_params = log.get("num_params", 0) if log else 0
    if num_params >= 1_000_000_000:
        params_str = f"{num_params / 1_000_000_000:.2f}B"
    else:
        params_str = f"{num_params / 1_000_000:.2f}M"

    print(f"  {fname:<35} Acc: {accuracy:.2f}%  "
          f"Avg infer: {avg_per_img*1000:.2f}ms/img  "
          f"Params: {params_str}")

    return {
        "name": fname, "stem": stem,
        "accuracy": accuracy,
        "infer_time_per_img": avg_per_img,
        "total_test_time": round(total_infer, 3),
        "num_test_samples": total,
        "num_params": num_params,
        "is_ab": is_ab,
        "log": log,
    }


def test_all(onnx_dir):
    p = Path(onnx_dir)
    if not p.exists():
        print(f"Directory not found: {onnx_dir}")
        return []

    files = sorted(p.glob("*.onnx"))
    if not files:
        print("No ONNX files found.")
        return []

    print(f"\n=== Testing {len(files)} ONNX Model(s) ===")
    results = []
    for f in files:
        r = test_onnx_model(f)
        if r:
            results.append(r)
    return results


def _collect_mnist_results(results):
    return [r for r in results if r and not r["is_ab"]]


def _collect_ab_results(results):
    return [r for r in results if r and r["is_ab"]]


def _chart_js(mnist_results, ab_results):
    datasets_mnist = []
    datasets_ab = []
    mnist_epochs = []
    ab_epochs = []

    for r in mnist_results:
        if not r.get("log") or not r["log"].get("history"):
            continue
        h = r["log"]["history"]
        if not mnist_epochs:
            mnist_epochs = [e["epoch"] for e in h]
        color = CHART_COLORS.get(r["stem"], "#333")
        datasets_mnist.append(
            f"{{label: '{r['stem']}', data: {json.dumps([e['val_acc'] for e in h])}, "
            f"borderColor: '{color}', backgroundColor: '{color}22', fill: true, tension: 0.2}}"
        )

    for r in ab_results:
        if not r.get("log") or not r["log"].get("history"):
            continue
        h = r["log"]["history"]
        if not ab_epochs:
            ab_epochs = [e["epoch"] for e in h]
        color = CHART_COLORS.get(r["stem"], "#333")
        datasets_ab.append(
            f"{{label: '{r['stem']}', data: {json.dumps([e['val_acc'] for e in h])}, "
            f"borderColor: '{color}', backgroundColor: '{color}22', fill: true, tension: 0.2}}"
        )

    return mnist_epochs, datasets_mnist, ab_epochs, datasets_ab


def _format_params(num):
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.2f}B"
    return f"{num / 1_000_000:.2f}M"


def _results_table(results):
    rows = []
    for r in results:
        log = r.get("log")
        if log and log.get("history"):
            epochs_run = len(log["history"])
            avg_epoch = log["total_train_time"] / epochs_run
            avg_epoch_str = f"{avg_epoch:.2f}s"
        else:
            avg_epoch_str = "N/A"

        rows.append(
            f"<tr><td>{r['stem']}</td><td>{r['accuracy']:.2f}%</td>"
            f"<td>{avg_epoch_str}</td>"
            f"<td>{r['total_test_time']:.2f}s</td>"
            f"<td>{r['infer_time_per_img']*1000:.2f}ms</td>"
            f"<td>{_format_params(r['num_params'])}</td></tr>"
        )
    return "\n".join(rows)


def generate_html_report(onnx_dir, results):
    mnist_results = _collect_mnist_results(results)
    ab_results = _collect_ab_results(results)
    mnist_epochs, ds_mnist, ab_epochs, ds_ab = _chart_js(mnist_results, ab_results)
    has_mnist_chart = len(ds_mnist) > 0
    has_ab_chart = len(ds_ab) > 0

    html = []
    a = html.append

    a("<!DOCTYPE html>")
    a("<html lang='en'><head>")
    a("<meta charset='utf-8'>")
    a("<title>Deep Learning Vision Report</title>")
    a("<script src='https://cdn.jsdelivr.net/npm/chart.js@4'></script>")
    a("<style>")
    a("body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;")
    a("max-width:1000px;margin:auto;padding:2em;background:#fafafa;color:#333}")
    a("h1{color:#222;border-bottom:3px solid #4a90d9;padding-bottom:.3em}")
    a("h2{color:#444;margin-top:2em}")
    a("h3{color:#555}")
    a(".info{background:#fff;border-left:4px solid #4a90d9;padding:.8em 1.2em;")
    a("margin:1em 0;border-radius:0 6px 6px 0;box-shadow:0 1px 3px rgba(0,0,0,.08)}")
    a("canvas{max-height:420px;margin:1.5em 0;background:#fff;border-radius:6px;")
    a("padding:.5em;box-shadow:0 1px 4px rgba(0,0,0,.06)}")
    a("table{border-collapse:collapse;width:100%;margin:1em 0;")
    a("background:#fff;border-radius:6px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.06)}")
    a("th,td{border:1px solid #e0e0e0;padding:10px 12px;text-align:center}")
    a("th{background:#f0f4f8;font-weight:600;color:#444}")
    a("tr:nth-child(even){background:#f9fafb}")
    a(".note{color:#888;font-style:italic;margin-bottom:1em}")
    a("</style></head><body>")

    a("<h1>Deep Learning Vision Report</h1>")
    a(f"<p>Generated from <code>{Path(onnx_dir).resolve()}</code></p>")

    a("<h2>Section #1 \u2014 LeNet-5 &amp; MNIST</h2>")
    a(f"<div class='info'><p>{MNIST_DESC}</p></div>")

    if has_mnist_chart:
        a("<h3>Validation Accuracy over Epochs</h3>")
        a("<canvas id='mnistChart'></canvas>")
    else:
        a("<p class='note'>Training history not available \u2014 chart skipped.</p>")

    a("<h3>Test Results</h3>")
    if mnist_results:
        a("<table><tr><th>Model</th><th>Accuracy</th><th>Avg Epoch Time</th>"
          "<th>Total Test Time</th><th>Avg Infer/Img</th><th>Params</th></tr>")
        a(_results_table(mnist_results))
        a("</table>")
    else:
        a("<p>No MNIST ONNX models found.</p>")

    a("<h2>Section #2 \u2014 Transfer Learning</h2>")
    a(f"<div class='info'><p>{AB_DESC}</p></div>")

    if has_ab_chart:
        a("<h3>Validation Accuracy over Epochs</h3>")
        a("<canvas id='abChart'></canvas>")
    else:
        a("<p class='note'>Training history not available \u2014 chart skipped.</p>")

    a("<h3>Performance Comparison</h3>")
    if ab_results:
        a("<table><tr><th>Model</th><th>Accuracy</th><th>Avg Epoch Time</th>"
          "<th>Total Test Time</th><th>Avg Infer/Img</th><th>Params</th></tr>")
        a(_results_table(ab_results))
        a("</table>")
    else:
        a("<p>No Ants &amp; Bees ONNX models found.</p>")

    a("<hr>")
    a(f"<p style='color:#999;font-size:.85em'>Report generated at {time.strftime('%Y-%m-%d %H:%M:%S')}</p>")

    a("<script>")
    if has_mnist_chart:
        a(f"new Chart(document.getElementById('mnistChart'),{{type:'line',"
          f"data:{{labels:{json.dumps(mnist_epochs)},"
          f"datasets:[{','.join(ds_mnist)}]}},"
          f"options:{{responsive:true,plugins:{{legend:{{position:'bottom'}},"
          f"title:{{display:true,text:'MNIST \u2014 Validation Accuracy'}},"
          f"tooltip:{{mode:'index',intersect:false}}}},"
          f"scales:{{y:{{min:80,max:100,title:{{display:true,text:'Accuracy (%)'}}}},"
          f"x:{{title:{{display:true,text:'Epoch'}}}}}}}}}});")

    if has_ab_chart:
        a(f"new Chart(document.getElementById('abChart'),{{type:'line',"
          f"data:{{labels:{json.dumps(ab_epochs)},"
          f"datasets:[{','.join(ds_ab)}]}},"
          f"options:{{responsive:true,plugins:{{legend:{{position:'bottom'}},"
          f"title:{{display:true,text:'Ants &amp; Bees \u2014 Validation Accuracy'}},"
          f"tooltip:{{mode:'index',intersect:false}}}},"
          f"scales:{{y:{{min:40,max:100,title:{{display:true,text:'Accuracy (%)'}}}},"
          f"x:{{title:{{display:true,text:'Epoch'}}}}}}}}}});")

    a("</script></body></html>")

    report_path = Path(onnx_dir) / "report.html"
    with open(report_path, "w") as f:
        f.write("\n".join(html))
    print(f"\nReport generated: {report_path}")
