
<?php
error_reporting(E_ALL);
ini_set('display_errors', '1');

$root = dirname(__DIR__);
$uploadDir = __DIR__ . '/uploads';

if (!is_dir($uploadDir)) {
    mkdir($uploadDir, 0775, true);
}

$result = null;
$error = null;
$uploadedImage = null;
$modelDir = $root . '/hasil_model';
$cnnModelAvailable = false;

foreach ([
    'brain_tumor_cnn.keras',
    'efficientnetb0_finetuned_best.keras',
    'resnet50_finetuned_best.keras',
    'best_model.keras',
    'model.keras',
    'cnn_model.keras'
] as $modelName) {
    if (is_file($modelDir . '/' . $modelName)) {
        $cnnModelAvailable = true;
        break;
    }
}

$sklearnModelAvailable = is_file($modelDir . '/brain_tumor_sklearn.joblib');
$modelAvailable = $cnnModelAvailable || $sklearnModelAvailable;
$activeModelLabel = $cnnModelAvailable
    ? 'Model CNN'
    : ($sklearnModelAvailable ? 'Model klasifikasi penelitian' : 'Model belum tersedia');

if ($_SERVER['REQUEST_METHOD'] === 'POST') {

    if (!isset($_FILES['mri_image']) ||
        $_FILES['mri_image']['error'] !== UPLOAD_ERR_OK) {

        $error = 'Pilih gambar MRI terlebih dahulu.';

    } else {

        $file = $_FILES['mri_image'];

        $allowed = ['image/jpeg', 'image/png', 'image/webp'];
        $mime = mime_content_type($file['tmp_name']);

        if (!$modelAvailable) {

            $error = 'Model belum tersedia. Jalankan proses training terlebih dahulu.';

        } elseif (!in_array($mime, $allowed, true)) {

            $error = 'Format gambar harus JPG, PNG, atau WEBP.';

        } elseif ($file['size'] > 10 * 1024 * 1024) {

            $error = 'Ukuran gambar maksimal 10 MB.';

        } else {

            $extension = match ($mime) {
                'image/jpeg' => 'jpg',
                'image/png' => 'png',
                'image/webp' => 'webp',
                default => 'jpg'
            };

            $filename = 'mri_' . bin2hex(random_bytes(8))
                . '.' . $extension;

            $destination = $uploadDir . '/' . $filename;

            if (!move_uploaded_file(
                $file['tmp_name'],
                $destination
            )) {

                $error = 'Gagal menyimpan gambar.';

            } else {

                $uploadedImage = 'uploads/' . $filename;

                $python = $root . '/.venv/Scripts/python.exe';

                if (!is_file($python)) {
                    $python = 'python';
                }

                $script = $cnnModelAvailable
                    ? __DIR__ . '/predict.py'
                    : __DIR__ . '/predict_sklearn.py';
                $explanationFilename = pathinfo($filename, PATHINFO_FILENAME)
                    . ($cnnModelAvailable ? '_gradcam.png' : '_occlusion.png');
                $explanationDestination = $uploadDir . '/' . $explanationFilename;

                $command = escapeshellarg($python)
                    . ' '
                    . escapeshellarg($script)
                    . ' --image '
                    . escapeshellarg($destination);

                $command .= $cnnModelAvailable
                    ? ' --gradcam-output ' . escapeshellarg($explanationDestination)
                    : ' --explanation-output ' . escapeshellarg($explanationDestination);

                $command .= ' 2>&1';

                $output = shell_exec($command);

                $decoded = json_decode(
                    trim((string)$output),
                    true
                );

                if (is_array($decoded) && !empty($decoded['success'])) {
                    $result = $decoded;
                } else {
                    $error = is_array($decoded)
                        ? ($decoded['message'] ?? 'Prediksi gagal.')
                        : 'Python tidak mengembalikan hasil JSON. Periksa Python dan model CNN.';
                }
            }
        }
    }
}
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Prediksi MRI | Brain Tumor Analysis</title>

    <link rel="stylesheet"
          href="assets/style.css?v=<?= filemtime(__DIR__ . '/assets/style.css') ?>">

    <style>
        .prediction-page {
            width: 100%;
            margin: 0;
            padding: 0 0 36px;
        }

        .prediction-header {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 24px;
            margin-bottom: 25px;
        }

        .prediction-header h1 {
            margin: 8px 0;
            font-size: clamp(26px, 3vw, 36px);
        }

        .prediction-header p {
            max-width: 650px;
            margin: 0;
            color: #91a5bf;
            font-size: 13px;
            line-height: 1.7;
        }

        .prediction-kicker {
            display: block;
            color: #38c8e8;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 1.6px;
        }

        .back-link {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 18px;
            color: #5cdbf5;
            font-size: 12px;
            font-weight: 700;
        }

        .model-pill {
            flex: 0 0 auto;
            padding: 10px 14px;
            color: #8de5bf;
            background: #103a30;
            border: 1px solid #21684e;
            border-radius: 999px;
            font-size: 11px;
        }

        .model-pill::before {
            display: inline-block;
            width: 7px;
            height: 7px;
            margin-right: 8px;
            content: "";
            background: #36d399;
            border-radius: 50%;
        }

        .prediction-layout {
            display: grid;
            grid-template-columns: minmax(0, 1fr);
            gap: 20px;
            align-items: start;
        }

        .prediction-layout.has-result {
            grid-template-columns: minmax(300px, .82fr) minmax(0, 1.18fr);
        }

        .upload-box,
        .result-box {
            background: #142238;
            border: 1px solid #263b55;
            padding: clamp(20px, 3vw, 28px);
            border-radius: 16px;
            box-shadow: 0 18px 45px rgba(0, 0, 0, .14);
        }

        .panel-kicker {
            display: block;
            margin-bottom: 9px;
            color: #66d8f2;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 1.1px;
        }

        .upload-box h2,
        .result-box h2 {
            margin: 0 0 8px;
            font-size: 19px;
        }

        .panel-description {
            margin: 0 0 20px;
            color: #91a5bf;
            font-size: 12px;
            line-height: 1.7;
        }

        .upload-dropzone {
            display: grid;
            gap: 8px;
            padding: 23px;
            text-align: center;
            background: #0c1727;
            border: 1px dashed #45617f;
            border-radius: 12px;
            cursor: pointer;
            transition: border-color .2s ease, background .2s ease;
        }

        .upload-dropzone:hover,
        .upload-dropzone:focus-within {
            background: #10233a;
            border-color: #38c8e8;
        }

        .upload-icon {
            display: grid;
            place-items: center;
            width: 42px;
            height: 42px;
            margin: 0 auto 3px;
            color: #5cdbf5;
            background: #153c55;
            border-radius: 12px;
            font-size: 19px;
        }

        .upload-dropzone strong {
            color: #e8f1fc;
            font-size: 12px;
        }

        .upload-dropzone small,
        .selected-file {
            color: #91a5bf;
            font-size: 10px;
        }

        .upload-input {
            position: absolute;
            width: 1px;
            height: 1px;
            overflow: hidden;
            clip: rect(0, 0, 0, 0);
            white-space: nowrap;
            clip-path: inset(50%);
        }

        .upload-input:focus-visible + .upload-dropzone {
            outline: 2px solid #38c8e8;
            outline-offset: 3px;
        }

        .selected-file {
            min-height: 16px;
            margin: 10px 0 14px;
            overflow-wrap: anywhere;
        }

        .upload-preview {
            display: none;
            width: 100%;
            max-height: 300px;
            object-fit: contain;
            margin: 14px auto 0;
            padding: 8px;
            background: #080f1b;
            border: 1px solid #263b55;
            border-radius: 11px;
        }

        .predict-button {
            display: flex;
            width: 100%;
            min-height: 46px;
            align-items: center;
            justify-content: center;
            gap: 9px;
            margin-top: 16px;
            border: 0;
            border-radius: 10px;
            color: #061521;
            background: linear-gradient(110deg, #38c8e8, #54dcbf);
            font: inherit;
            font-size: 12px;
            font-weight: 800;
            cursor: pointer;
            transition: transform .2s ease, filter .2s ease;
        }

        .predict-button:hover {
            filter: brightness(1.08);
            transform: translateY(-1px);
        }

        .upload-help {
            margin: 12px 0 0;
            color: #7189a6;
            font-size: 10px;
            line-height: 1.6;
            text-align: center;
        }

        .result-box {
            min-width: 0;
            background:
                radial-gradient(circle at 100% 0, rgba(56, 200, 232, .08), transparent 36%),
                #142238;
        }

        .result-title-row {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 12px;
        }

        .result-class {
            margin: 8px 0 4px;
            color: #5cdbf5;
            font-size: 25px;
            font-weight: 800;
            text-transform: capitalize;
        }

        .confidence-badge {
            flex: 0 0 auto;
            padding: 8px 11px;
            color: #8de5bf;
            background: #103a30;
            border: 1px solid #21684e;
            border-radius: 9px;
            font-size: 11px;
            font-weight: 800;
        }

        .result-image-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
            gap: 12px;
            margin: 17px 0 20px;
        }

        .result-image-card {
            min-width: 0;
            margin: 0;
            padding: 10px;
            background: #0c1727;
            border: 1px solid #263b55;
            border-radius: 12px;
        }

        .result-image-card img {
            display: block;
            width: 100%;
            height: 210px;
            object-fit: contain;
            background: #050a12;
            border-radius: 8px;
        }

        .result-image-card figcaption {
            margin-top: 8px;
            color: #91a5bf;
            font-size: 10px;
            text-align: center;
        }

        .probability-heading {
            margin: 0 0 12px;
            font-size: 13px;
        }

        .probability-list {
            display: grid;
            gap: 10px;
        }

        .probability-row {
            display: grid;
            grid-template-columns: minmax(75px, 100px) minmax(40px, 1fr) 54px;
            align-items: center;
            gap: 10px;
            color: #c8d8e9;
            font-size: 10px;
        }

        .probability-row strong {
            color: #e8f1fc;
            text-align: right;
        }

        .probability-track,
        .confidence-track {
            height: 8px;
            overflow: hidden;
            background: #263b55;
            border-radius: 999px;
        }

        .probability-fill,
        .confidence-fill {
            display: block;
            height: 100%;
            border-radius: inherit;
            background: linear-gradient(90deg, #269ecb, #38c8e8);
        }

        .confidence-track {
            height: 7px;
            margin: 10px 0 18px;
        }

        .disclaimer {
            margin: 18px 0 0;
            padding-top: 14px;
            color: #91a5bf;
            border-top: 1px solid #263b55;
            font-size: 10px;
            line-height: 1.7;
        }

        .explanation-note {
            margin: 14px 0 0;
            padding: 11px 13px;
            color: #ffd28b;
            background: #49341b;
            border: 1px solid #8b6127;
            border-radius: 9px;
            font-size: 11px;
            line-height: 1.6;
        }

        .heatmap-legend {
            display: flex;
            align-items: center;
            gap: 9px;
            margin: -5px 0 16px;
            color: #91a5bf;
            font-size: 10px;
        }

        .heatmap-legend-swatch {
            width: 76px;
            height: 9px;
            background: linear-gradient(90deg, rgba(255, 220, 0, .35), #ff3b18);
            border-radius: 999px;
        }

        .heatmap-method-note {
            margin: 0 0 14px;
            padding: 10px 12px;
            color: #b7c8dc;
            background: #0c192a;
            border: 1px solid #263b55;
            border-radius: 9px;
            font-size: 10px;
            line-height: 1.6;
        }

        .error-box {
            padding: 15px;
            margin-bottom: 18px;
            color: #ffd28b;
            background: #49341b;
            border: 1px solid #8b6127;
            border-radius: 10px;
            font-size: 12px;
        }

        @media (max-width: 820px) {
            .prediction-layout.has-result {
                grid-template-columns: 1fr;
            }
        }

        @media (max-width: 560px) {
            .prediction-page {
                padding-top: 22px;
            }

            .prediction-header {
                flex-direction: column;
                gap: 14px;
            }

            .model-pill {
                order: -1;
            }

            .result-image-card img {
                height: 190px;
            }
        }
    </style>
</head>
<body>

<button class="mobile-menu" id="mobileMenu" aria-label="Buka menu">☰</button>

<div class="layout">
    <aside class="sidebar" id="sidebar">
        <div class="brand">
            <div class="brand-icon">🧠</div>
            <div>
                <h2>Brain Tumor</h2>
                <small>MRI Classification System</small>
            </div>
        </div>

        <div class="menu-title">MENU UTAMA</div>
        <nav class="navigation">
            <a href="index.php#dashboard" class="nav-link"><span>▦</span> Dashboard</a>
            <a href="index.php#dataset" class="nav-link"><span>▤</span> Analisis Dataset</a>
            <a href="index.php#visualisasi" class="nav-link"><span>▥</span> Visualisasi Data</a>
            <a href="index.php#training" class="nav-link"><span>◷</span> Training Model</a>
            <a href="index.php#evaluasi" class="nav-link"><span>▣</span> Evaluasi Model</a>
            <a href="index.php#galeri" class="nav-link"><span>▧</span> Galeri MRI</a>
            <a href="predict.php" class="nav-link active"><span>✚</span> Prediksi MRI</a>
            <a href="index.php#tentang" class="nav-link"><span>ⓘ</span> Tentang Proyek</a>
        </nav>

        <div class="sidebar-footer">
            <span class="online-dot"></span>
            Local Research System
        </div>
    </aside>

    <main class="main">
        <header class="topbar">
            <div>
                <p class="eyebrow">MEDICAL IMAGE ANALYTICS</p>
                <h1>Brain Tumor Analysis</h1>
                <p class="subtitle">Dashboard penelitian klasifikasi citra MRI otak</p>
            </div>
            <div class="status"><span></span>Research Dashboard</div>
        </header>

        <div class="prediction-page">
            <section id="prediksi" class="content-section active-view">

    <header class="prediction-header">
        <div>
            <a href="index.php" class="back-link">← Kembali ke Dashboard</a>
            <span class="prediction-kicker">MRI CLASSIFICATION</span>
            <h1>Prediksi MRI</h1>
            <p>
                Unggah satu citra MRI untuk melihat kelas prediksi dan probabilitas
                setiap kelas. Hasil uji juga menampilkan heatmap area yang paling
                memengaruhi prediksi model.
            </p>
        </div>
        <div class="model-pill"><?= htmlspecialchars($activeModelLabel) ?></div>
    </header>

    <?php if ($error): ?>
        <div class="error-box" role="alert">
            <?= htmlspecialchars($error) ?>
        </div>
    <?php endif; ?>

    <main class="prediction-layout <?= $result ? 'has-result' : '' ?>">
        <section class="upload-box" id="uploadPanel">
            <span class="panel-kicker">LANGKAH 1</span>
            <h2>Pilih MRI untuk diklasifikasikan</h2>
            <p class="panel-description">
                Sistem akan menentukan kelas tumor dan probabilitasnya. Pilih satu
                file MRI (JPG, PNG, atau WEBP, maksimal 10 MB).
            </p>

            <form method="POST" enctype="multipart/form-data">
                <input
                    class="upload-input"
                    type="file"
                    name="mri_image"
                    id="mri_image"
                    accept=".jpg,.jpeg,.png,.webp"
                    required
                >
                <label class="upload-dropzone" for="mri_image">
                    <span class="upload-icon" aria-hidden="true">↑</span>
                    <strong>Pilih citra MRI dari perangkat</strong>
                    <small>JPG · PNG · WEBP</small>
                </label>
                <p class="selected-file" id="selected_file" aria-live="polite">
                    Belum ada file yang dipilih
                </p>

                <img
                    id="upload_preview"
                    class="upload-preview"
                    alt="Pratinjau citra MRI yang dipilih"
                >

                <button type="submit" class="predict-button">
                    Jalankan Klasifikasi <span aria-hidden="true">→</span>
                </button>
                <p class="upload-help">
                    Hasil klasifikasi merupakan keluaran model penelitian, bukan diagnosis medis.
                </p>
            </form>
        </section>

        <?php if ($result): ?>
            <?php
            $predictionLabel = strtolower((string)$result['prediction']) === 'notumor'
                ? 'No Tumor'
                : ucfirst((string)$result['prediction']);
            $confidencePercent = max(
                0,
                min(100, (float)$result['confidence'] * 100)
            );
            $explanationFilename = $result['explanation'] ?? null;
            $explanationMethod = $result['explanation_method'] ?? null;
            ?>
            <section class="result-box" aria-labelledby="resultHeading">
                <div class="result-title-row">
                    <div>
                        <span class="panel-kicker">LANGKAH 2 · HASIL</span>
                        <h2 id="resultHeading">Prediksi dan heatmap</h2>
                    </div>
                    <span class="confidence-badge">
                        <?= number_format($confidencePercent, 2) ?>%
                    </span>
                </div>

                <div class="result-class"><?= htmlspecialchars($predictionLabel) ?></div>
                <div class="confidence-track" aria-label="Confidence prediksi">
                    <span class="confidence-fill"
                          style="width: <?= number_format($confidencePercent, 2, '.', '') ?>%"></span>
                </div>

                <div class="result-image-grid">
                    <?php if ($uploadedImage): ?>
                        <figure class="result-image-card">
                            <img
                                src="<?= htmlspecialchars($uploadedImage) ?>"
                                alt="Citra MRI yang diuji"
                            >
                            <figcaption>Citra MRI asli</figcaption>
                        </figure>
                    <?php endif; ?>

                    <?php if ($explanationFilename): ?>
                        <figure class="result-image-card">
                            <img
                                src="<?= htmlspecialchars('uploads/' . $explanationFilename) ?>"
                                alt="Heatmap <?= htmlspecialchars((string)$explanationMethod) ?> pada MRI"
                            >
                            <figcaption>
                                Heatmap · <?= htmlspecialchars((string)$explanationMethod) ?>
                            </figcaption>
                        </figure>
                    <?php endif; ?>
                </div>

                <?php if ($explanationFilename): ?>
                    <div class="heatmap-legend" aria-label="Legenda heatmap">
                        <span class="heatmap-legend-swatch" aria-hidden="true"></span>
                        Area lebih terang = pengaruh lebih besar pada keluaran model
                    </div>
                <?php endif; ?>

                <?php if ($explanationMethod === 'Occlusion sensitivity'): ?>
                    <p class="heatmap-method-note">
                        Model aktif bukan CNN. Heatmap ini memakai occlusion sensitivity,
                        bukan Grad-CAM CNN, dan tidak memastikan lokasi tumor.
                    </p>
                <?php endif; ?>

                <?php if (!empty($result['explanation_warning'])): ?>
                    <p class="explanation-note" role="status">
                        Heatmap tidak dapat dibuat:
                        <?= htmlspecialchars($result['explanation_warning']) ?>
                    </p>
                <?php endif; ?>

                <?php if (!empty($result['probabilities'])): ?>
                    <h3 class="probability-heading">Probabilitas setiap kelas</h3>
                    <div class="probability-list">
                        <?php foreach ($result['probabilities'] as $label => $probability): ?>
                            <?php
                            $probabilityPercent = max(0, min(100, (float)$probability * 100));
                            $displayLabel = strtolower((string)$label) === 'notumor'
                                ? 'No Tumor'
                                : ucfirst((string)$label);
                            ?>
                            <div class="probability-row">
                                <span><?= htmlspecialchars($displayLabel) ?></span>
                                <div class="probability-track">
                                    <span class="probability-fill"
                                          style="width: <?= number_format($probabilityPercent, 2, '.', '') ?>%"></span>
                                </div>
                                <strong><?= number_format($probabilityPercent, 2) ?>%</strong>
                            </div>
                        <?php endforeach; ?>
                    </div>
                <?php endif; ?>

                <p class="disclaimer">
                    Confidence menunjukkan tingkat keyakinan model, bukan kepastian diagnosis.
                    Heatmap menunjukkan area yang memengaruhi prediksi model, bukan
                    penanda pasti lokasi tumor. Hasil ini bukan diagnosis medis.
                </p>
            </section>
        <?php endif; ?>
            </main>
            </section>
        </div>
    </main>
</div>

<script>
const mobileMenu = document.getElementById("mobileMenu");
const sidebar = document.getElementById("sidebar");

mobileMenu.addEventListener("click", function () {
    sidebar.classList.toggle("open");
});

document.addEventListener("click", function (event) {
    if (!sidebar.contains(event.target) && !mobileMenu.contains(event.target)) {
        sidebar.classList.remove("open");
    }
});

const imageInput = document.getElementById("mri_image");
const preview = document.getElementById("upload_preview");
const selectedFile = document.getElementById("selected_file");
let previewUrl = null;

imageInput.addEventListener("change", function () {
    const file = imageInput.files[0];

    if (!file) {
        preview.style.display = "none";
        preview.removeAttribute("src");
        selectedFile.textContent = "Belum ada file yang dipilih";
        return;
    }

    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
    }

    previewUrl = URL.createObjectURL(file);
    preview.src = previewUrl;
    preview.style.display = "block";
    selectedFile.textContent = file.name;
});
</script>

</body>
</html>
