
<?php
error_reporting(E_ALL);
ini_set('display_errors', '1');

require_once __DIR__ . '/db.php';

$root = dirname(__DIR__);

$categories = [
    'glioma' => ['name' => 'Glioma', 'color' => '#38bdf8'],
    'meningioma' => ['name' => 'Meningioma', 'color' => '#818cf8'],
    'notumor' => ['name' => 'No Tumor', 'color' => '#34d399'],
    'pituitary' => ['name' => 'Pituitary', 'color' => '#fbbf24']
];

$counts = array_fill_keys(array_keys($categories), 0);
$total = 0;
$train = 0;
$test = 0;
$databaseError = null;

function h($value) {
    return htmlspecialchars((string)$value, ENT_QUOTES, 'UTF-8');
}

function imageUrl($relativePath) {
    $relativePath = ltrim(str_replace('\\', '/', $relativePath), '/');
    return 'media.php?file=' . rawurlencode($relativePath);
}

function graphFile($folder, $filename) {
    global $root;

    $path = $root . '/' . $folder . '/' . $filename;

    if (is_file($path)) {
        return imageUrl($folder . '/' . $filename) . '&v=' . filemtime($path);
    }

    return null;
}

function pieSlices($values, $categories) {
    $total = array_sum($values);
    if ($total <= 0) {
        return [];
    }

    $slices = [];
    $startAngle = -90;
    $radius = 100;
    $center = 130;

    foreach ($categories as $key => $category) {
        $value = (int)($values[$key] ?? 0);
        if ($value <= 0) {
            continue;
        }

        $endAngle = $startAngle + ($value / $total) * 360;
        $startRadians = deg2rad($startAngle);
        $endRadians = deg2rad($endAngle);
        $startX = $center + $radius * cos($startRadians);
        $startY = $center + $radius * sin($startRadians);
        $endX = $center + $radius * cos($endRadians);
        $endY = $center + $radius * sin($endRadians);
        $largeArc = ($endAngle - $startAngle) > 180 ? 1 : 0;

        if (($value / $total) >= 0.999999) {
            $path = null;
        } else {
            $path = sprintf(
                'M %1$.2f %1$.2f L %2$.2f %3$.2f A %4$.2f %4$.2f 0 %5$d 1 %6$.2f %7$.2f Z',
                $center,
                $startX,
                $startY,
                $radius,
                $largeArc,
                $endX,
                $endY
            );
        }

        $slices[] = [
            'path' => $path,
            'color' => $category['color'],
            'name' => $category['name'],
            'count' => $value,
            'percentage' => ($value / $total) * 100
        ];
        $startAngle = $endAngle;
    }

    return $slices;
}

function getSamples($category, $limit = 2) {
    global $root;

    $directories = [
        $root . '/train/train/' . $category,
        $root . '/train/' . $category,
        $root . '/preprocessed/preprocessed/train/' . $category,
        $root . '/preprocessed/train/' . $category
    ];
    $files = [];

    foreach ($directories as $directory) {
        if (!is_dir($directory)) {
            continue;
        }

        foreach (['jpg', 'jpeg', 'png', 'webp'] as $extension) {
            $found = glob($directory . '/*.' . $extension);
            if ($found) {
                $files = array_merge($files, $found);
            }

            $foundUpper = glob($directory . '/*.' . strtoupper($extension));
            if ($foundUpper) {
                $files = array_merge($files, $foundUpper);
            }
        }
    }

    $files = array_values(array_unique($files));
    sort($files);

    $result = [];

    foreach (array_slice($files, 0, $limit) as $file) {
        $relativePath = str_replace(
            '\\',
            '/',
            substr($file, strlen($root) + 1)
        );
        $result[] = imageUrl($relativePath);
    }

    return $result;
}

function getGalleryImages($category) {
    global $root;

    $files = [];
    $sourceDirectories = [
        $root . '/train/train/' . $category,
        $root . '/test/test/' . $category
    ];

    foreach ($sourceDirectories as $directory) {
        if (!is_dir($directory)) {
            continue;
        }

        foreach (glob($directory . '/*') ?: [] as $file) {
            if (is_file($file) && in_array(
                strtolower(pathinfo($file, PATHINFO_EXTENSION)),
                ['jpg', 'jpeg', 'png', 'webp'],
                true
            )) {
                $files[] = $file;
            }
        }
    }

    if (!$files) {
        foreach ([
            $root . '/preprocessed/preprocessed/train/' . $category,
            $root . '/preprocessed/preprocessed/test/' . $category,
            $root . '/preprocessed/train/' . $category,
            $root . '/preprocessed/test/' . $category
        ] as $directory) {
            if (!is_dir($directory)) {
                continue;
            }

            foreach (glob($directory . '/*') ?: [] as $file) {
                if (is_file($file) && in_array(
                    strtolower(pathinfo($file, PATHINFO_EXTENSION)),
                    ['jpg', 'jpeg', 'png', 'webp'],
                    true
                )) {
                    $files[] = $file;
                }
            }
        }
    }

    sort($files, SORT_NATURAL | SORT_FLAG_CASE);
    $images = [];

    foreach ($files as $file) {
        $relativePath = str_replace(
            '\\',
            '/',
            substr($file, strlen($root) + 1)
        );
        $images[] = [
            'src' => imageUrl($relativePath),
            'label' => $category
        ];
    }

    return $images;
}

// Ambil statistik database secara dinamis.
if ($conn) {
    try {
        $columns = [];
        $columnResult = $conn->query("SHOW COLUMNS FROM images");

        if (!$columnResult) {
            throw new Exception("Tabel images tidak ditemukan.");
        }

        while ($column = $columnResult->fetch_assoc()) {
            $columns[] = $column['Field'];
        }

        $labelColumn = null;
        $splitColumn = null;

        foreach (['label', 'class', 'category'] as $candidate) {
            if (in_array($candidate, $columns, true)) {
                $labelColumn = $candidate;
                break;
            }
        }

        foreach (['split_name', 'split', 'subset', 'data_split'] as $candidate) {
            if (in_array($candidate, $columns, true)) {
                $splitColumn = $candidate;
                break;
            }
        }

        $result = $conn->query("SELECT COUNT(*) AS total FROM images");
        $total = (int)$result->fetch_assoc()['total'];

        if ($labelColumn) {
            $sql = "SELECT `$labelColumn` AS label, COUNT(*) AS total
                    FROM images GROUP BY `$labelColumn`";

            $result = $conn->query($sql);

            while ($row = $result->fetch_assoc()) {
                $label = strtolower(trim($row['label']));

                if (isset($counts[$label])) {
                    $counts[$label] = (int)$row['total'];
                }
            }
        }

        if ($splitColumn) {
            $sql = "SELECT LOWER(`$splitColumn`) AS split_name,
                           COUNT(*) AS total
                    FROM images GROUP BY `$splitColumn`";

            $result = $conn->query($sql);

            while ($row = $result->fetch_assoc()) {
                if ($row['split_name'] === 'train') {
                    $train = (int)$row['total'];
                } elseif ($row['split_name'] === 'test') {
                    $test = (int)$row['total'];
                }
            }
        }

    } catch (Throwable $e) {
        $databaseError = $e->getMessage();
    }
} else {
    $databaseError = "Tidak dapat terhubung ke database: " . ($databaseError ?? 'Unknown error');
}

// Lokasi grafik asli.
$graphs = [
    'distribution' => graphFile('visualisasi', 'distribusi_label.png'),
    'split' => graphFile('visualisasi', 'distribusi_split.png'),
    'train_test' => graphFile('visualisasi', 'distribusi_train_test_label.png'),
    'training_accuracy' => graphFile('hasil_model', 'grafik_training_accuracy.png'),
    'training_loss' => graphFile('hasil_model', 'grafik_training_loss.png'),
    'confusion' => graphFile('hasil_model', 'confusion_matrix.png')
];

$reportPath = $root . '/hasil_model/classification_report.txt';
$report = is_file($reportPath) ? file_get_contents($reportPath) : null;

$totalByCategory = array_sum($counts);
$accuracy = null;
$precision = null;
$recall = null;
$f1 = null;

if ($report) {
    if (preg_match('/accuracy\s*:?\s+([0-9.]+)/i', $report, $matches)) {
        $accuracy = (float)$matches[1];
    }
    if (preg_match('/weighted avg\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)/i', $report, $matches)) {
        $precision = (float)$matches[1];
        $recall = (float)$matches[2];
        $f1 = (float)$matches[3];
    } elseif (preg_match_all('/^\s*(glioma|meningioma|notumor|pituitary)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+(\d+)/mi', $report, $matches, PREG_SET_ORDER)) {
        $supportTotal = 0;
        $precisionTotal = 0;
        $recallTotal = 0;
        $f1Total = 0;

        foreach ($matches as $metric) {
            $support = (int)$metric[5];
            $supportTotal += $support;
            $precisionTotal += (float)$metric[2] * $support;
            $recallTotal += (float)$metric[3] * $support;
            $f1Total += (float)$metric[4] * $support;
        }

        if ($supportTotal > 0) {
            $precision = $precisionTotal / $supportTotal;
            $recall = $recallTotal / $supportTotal;
            $f1 = $f1Total / $supportTotal;
        }
    }
}

$pieChart = pieSlices($counts, $categories);
$galleryImages = [];
$aboutSamples = [];
foreach ($categories as $key => $category) {
    $galleryImages = array_merge($galleryImages, getGalleryImages($key));
    $aboutSamples[$key] = getSamples($key, 1)[0] ?? null;
}
?>

<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Brain Tumor Analysis | MRI Classification</title>

    <meta name="description"
          content="Dashboard penelitian klasifikasi tumor otak menggunakan citra MRI dan CNN.">

    <link rel="stylesheet"
          href="assets/style.css?v=<?= filemtime(__DIR__ . '/assets/style.css') ?>">

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
          rel="stylesheet">
</head>

<body>

<button class="mobile-menu" id="mobileMenu" aria-label="Buka menu">
    ☰
</button>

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
            <a href="#dashboard" class="nav-link active">
                <span>▦</span> Dashboard
            </a>

            <a href="#dataset" class="nav-link">
                <span>▤</span> Analisis Dataset
            </a>

            <a href="#visualisasi" class="nav-link">
                <span>▥</span> Visualisasi Data
            </a>

            <a href="#training" class="nav-link">
                <span>◷</span> Training Model
            </a>

            <a href="#evaluasi" class="nav-link">
                <span>▣</span> Evaluasi Model
            </a>

            <a href="#galeri" class="nav-link">
                <span>▧</span> Galeri MRI
            </a>

            <a href="predict.php" class="nav-link">
                <span>✚</span> Prediksi MRI
            </a>

            <a href="#tentang" class="nav-link">
                <span>ⓘ</span> Tentang Proyek
            </a>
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

            <div class="status">
                <span></span> Research Dashboard
            </div>
        </header>

        <?php if ($databaseError): ?>
            <div class="notice warning">
                <strong>Koneksi database perlu diperiksa.</strong>
                <?= h($databaseError) ?>
            </div>
        <?php else: ?>
            <div class="notice success">
                <strong>Database terhubung.</strong>
                Statistik ditampilkan berdasarkan tabel images.
            </div>
        <?php endif; ?>

        <section id="dashboard" class="content-section active-view">

            <div class="hero">
                <div class="hero-content">
                    <span class="hero-tag">BRAIN MRI CLASSIFICATION</span>

                    <h2>Analisis dan Klasifikasi Tumor Otak Berbasis MRI</h2>

                    <p>
                        Sistem penelitian untuk mengklasifikasikan citra MRI
                        otak ke dalam empat kategori menggunakan pendekatan
                        deep learning dan Convolutional Neural Network.
                    </p>

                    <a href="#visualisasi" class="primary-button">
                        Lihat Visualisasi →
                    </a>
                </div>

                <div class="brain-decoration">🧠</div>
            </div>

            <div class="section-heading">
                <div>
                    <h2>Ringkasan Penelitian</h2>
                    <p>Informasi dataset yang tersimpan pada database.</p>
                </div>
            </div>

            <div class="stats-grid">

                <article class="stat-card">
                    <div class="stat-icon blue">▧</div>
                    <p>Total Dataset</p>
                    <h3><?= number_format($total, 0, ',', '.') ?></h3>
                    <small>Data citra MRI</small>
                </article>

                <article class="stat-card">
                    <div class="stat-icon purple">◈</div>
                    <p>Total Kategori</p>
                    <h3>04</h3>
                    <small>Kelas klasifikasi</small>
                </article>

                <article class="stat-card">
                    <div class="stat-icon green">▤</div>
                    <p>Data Training</p>
                    <h3><?= number_format($train, 0, ',', '.') ?></h3>
                    <small>Data pelatihan</small>
                </article>

                <article class="stat-card">
                    <div class="stat-icon orange">▣</div>
                    <p>Data Testing</p>
                    <h3><?= number_format($test, 0, ',', '.') ?></h3>
                    <small>Data pengujian</small>
                </article>

            </div>

        </section>

        <section id="dataset" class="content-section">

            <div class="section-heading">
                <div>
                    <h2>Analisis Dataset</h2>
                    <p>Empat kategori klasifikasi citra MRI.</p>
                </div>
            </div>

            <div class="category-grid">

                <?php foreach ($categories as $key => $category): ?>

                    <?php
                    $percentage = $totalByCategory > 0
                        ? ($counts[$key] / $totalByCategory) * 100
                        : 0;

                    $samples = getSamples($key, 1);
                    ?>

                    <article class="category-card">

                        <?php if (!empty($samples)): ?>
                            <img src="<?= h($samples[0]) ?>"
                                 alt="Contoh MRI <?= h($category['name']) ?>"
                                 loading="lazy">
                        <?php else: ?>
                            <div class="image-placeholder">MRI</div>
                        <?php endif; ?>

                        <div class="category-body">
                            <h3><?= h($category['name']) ?></h3>

                            <strong>
                                <?= number_format($counts[$key], 0, ',', '.') ?>
                                gambar
                            </strong>

                            <div class="progress">
                                <div style="width: <?= $percentage ?>%;
                                    background: <?= h($category['color']) ?>"></div>
                            </div>

                            <small><?= number_format($percentage, 1) ?>% dari data kategori</small>
                            <a href="#galeri"
                               class="category-view-link"
                               data-gallery-shortcut="<?= h($key) ?>">
                                Jelajahi semua gambar <span aria-hidden="true">→</span>
                            </a>
                        </div>

                    </article>

                <?php endforeach; ?>

            </div>

        </section>

        <section id="visualisasi" class="content-section">

            <div class="section-heading">
                <div>
                    <h2>Visualisasi Data</h2>
                    <p>Grafik hasil analisis dataset yang telah dibuat.</p>
                </div>
            </div>

            <div class="chart-grid">

                <?php
                $datasetCharts = [
                    ['distribution', 'Distribusi Label', 'Jumlah citra berdasarkan kategori.'],
                    ['split', 'Distribusi Train dan Test', 'Perbandingan jumlah data pelatihan dan pengujian.'],
                    ['train_test', 'Distribusi Label Train dan Test', 'Distribusi kategori pada masing-masing subset.']
                ];
                ?>

                <?php foreach ($datasetCharts as $chart): ?>

                    <article class="chart-card">
                        <h3><?= h($chart[1]) ?></h3>
                        <p><?= h($chart[2]) ?></p>

                        <?php if ($graphs[$chart[0]]): ?>
                            <a href="<?= h($graphs[$chart[0]]) ?>" target="_blank">
                                <img class="chart-image"
                                     src="<?= h($graphs[$chart[0]]) ?>"
                                     alt="<?= h($chart[1]) ?>"
                                     loading="lazy">
                            </a>
                        <?php else: ?>
                            <div class="empty-chart">
                                File grafik belum ditemukan.
                            </div>
                        <?php endif; ?>
                    </article>

                <?php endforeach; ?>

                <article class="chart-card pie-card">
                    <h3>Proporsi Kategori MRI</h3>
                    <p>Persentase jumlah gambar untuk setiap kelas pada dataset.</p>

                    <?php if ($pieChart): ?>
                        <div class="pie-layout">
                            <svg class="pie-chart"
                                 viewBox="0 0 260 260"
                                 role="img"
                                 aria-label="Grafik lingkaran proporsi kategori dataset">
                                <?php foreach ($pieChart as $slice): ?>
                                    <?php if ($slice['path'] === null): ?>
                                        <circle cx="130" cy="130" r="100"
                                                fill="<?= h($slice['color']) ?>"></circle>
                                    <?php else: ?>
                                        <path d="<?= h($slice['path']) ?>"
                                              fill="<?= h($slice['color']) ?>"
                                              stroke="#142238"
                                              stroke-width="2"></path>
                                    <?php endif; ?>
                                <?php endforeach; ?>
                                <circle cx="130" cy="130" r="55" fill="#142238"></circle>
                                <text x="130" y="126" text-anchor="middle" class="pie-total">
                                    <?= number_format($totalByCategory, 0, ',', '.') ?>
                                </text>
                                <text x="130" y="148" text-anchor="middle" class="pie-caption">
                                    total gambar
                                </text>
                            </svg>

                            <div class="pie-legend">
                                <?php foreach ($pieChart as $slice): ?>
                                    <div class="pie-legend-item">
                                        <span class="pie-swatch"
                                              style="background: <?= h($slice['color']) ?>"></span>
                                        <span><?= h($slice['name']) ?></span>
                                        <strong><?= number_format($slice['percentage'], 1) ?>%</strong>
                                        <small><?= number_format($slice['count'], 0, ',', '.') ?> gambar</small>
                                    </div>
                                <?php endforeach; ?>
                            </div>
                        </div>
                    <?php else: ?>
                        <div class="empty-chart">Data label belum tersedia untuk membuat grafik.</div>
                    <?php endif; ?>
                </article>

            </div>

        </section>

        <section id="training" class="content-section">

            <div class="section-heading">
                <div>
                    <h2>Training Model</h2>
                    <p>Visualisasi proses pelatihan model.</p>
                </div>
            </div>

            <div class="training-grid">
                <article class="chart-card training-chart-card">
                    <h3>Training Accuracy</h3>
                    <p>Perbandingan akurasi training dan validation per epoch.</p>

                    <?php if ($graphs['training_accuracy']): ?>
                        <a href="<?= h($graphs['training_accuracy']) ?>" target="_blank">
                            <img class="chart-image"
                                 src="<?= h($graphs['training_accuracy']) ?>"
                                 alt="Grafik training dan validation accuracy">
                        </a>
                    <?php else: ?>
                        <div class="empty-chart">Grafik accuracy belum tersedia.</div>
                    <?php endif; ?>
                </article>

                <article class="chart-card training-chart-card">
                    <h3>Training Loss</h3>
                    <p>Perbandingan loss training dan validation per epoch.</p>

                    <?php if ($graphs['training_loss']): ?>
                        <a href="<?= h($graphs['training_loss']) ?>" target="_blank">
                            <img class="chart-image"
                                 src="<?= h($graphs['training_loss']) ?>"
                                 alt="Grafik training dan validation loss">
                        </a>
                    <?php else: ?>
                        <div class="empty-chart">Grafik loss belum tersedia.</div>
                    <?php endif; ?>
                </article>
            </div>

        </section>

        <section id="evaluasi" class="content-section">

            <div class="section-heading">
                <div>
                    <h2>Evaluasi Model</h2>
                    <p>Hasil pengujian klasifikasi model.</p>
                </div>
            </div>

            <div class="metric-grid">
                <article class="metric-card">
                    <span>Accuracy</span>
                    <strong><?= $accuracy !== null ? number_format($accuracy * 100, 2) . '%' : '-' ?></strong>
                </article>
                <article class="metric-card">
                    <span>Precision</span>
                    <strong><?= $precision !== null ? number_format($precision * 100, 2) . '%' : '-' ?></strong>
                </article>
                <article class="metric-card">
                    <span>Recall</span>
                    <strong><?= $recall !== null ? number_format($recall * 100, 2) . '%' : '-' ?></strong>
                </article>
                <article class="metric-card">
                    <span>F1-Score</span>
                    <strong><?= $f1 !== null ? number_format($f1 * 100, 2) . '%' : '-' ?></strong>
                </article>
            </div>

            <article class="chart-card wide-card evaluation-matrix-card">
                <h3>Confusion Matrix</h3>
                <p>Perbandingan label sebenarnya dengan hasil prediksi model.</p>

                <?php if ($graphs['confusion']): ?>
                    <a href="<?= h($graphs['confusion']) ?>" target="_blank">
                        <img class="chart-image"
                             src="<?= h($graphs['confusion']) ?>"
                             alt="Confusion matrix">
                    </a>
                <?php else: ?>
                    <div class="empty-chart">confusion_matrix.png tidak ditemukan.</div>
                <?php endif; ?>
            </article>

            <?php if ($report): ?>
                <article class="chart-card report-card">
                    <h3>Classification Report</h3>
                    <pre><?= h($report) ?></pre>
                </article>
            <?php endif; ?>

        </section>

        <section id="galeri" class="content-section">

            <div class="section-heading">
                <div>
                    <h2>Galeri Citra MRI</h2>
                    <p>Pilih kategori untuk menelusuri seluruh citra MRI yang tersedia.</p>
                </div>
            </div>

            <div class="gallery-browser">
                <div class="gallery-filters" role="group" aria-label="Filter kategori MRI">
                    <button class="gallery-filter active" type="button" data-gallery-category="all">
                        Semua <span><?= number_format(count($galleryImages), 0, ',', '.') ?></span>
                    </button>
                    <?php foreach ($categories as $key => $category): ?>
                        <?php
                        $categoryImageCount = 0;
                        foreach ($galleryImages as $galleryImage) {
                            if ($galleryImage['label'] === $key) {
                                $categoryImageCount++;
                            }
                        }
                        ?>
                        <button class="gallery-filter" type="button"
                                data-gallery-category="<?= h($key) ?>">
                            <?= h($category['name']) ?>
                            <span><?= number_format($categoryImageCount, 0, ',', '.') ?></span>
                        </button>
                    <?php endforeach; ?>
                </div>

                <div class="gallery-toolbar">
                    <p id="galleryStatus" aria-live="polite"></p>
                </div>

                <div class="gallery-grid gallery-results" id="galleryGrid"></div>
                <nav class="gallery-pagination"
                     id="galleryPagination"
                     aria-label="Halaman galeri MRI"></nav>
                <div class="empty-chart" id="galleryEmpty" hidden>
                    Tidak ada gambar untuk kategori ini.
                </div>
            </div>

        </section>

        <section id="prediksi" class="content-section">

            <div class="prediction-banner">
                <div>
                    <span class="hero-tag">MRI CLASSIFICATION</span>
                    <h2>Klasifikasi Citra MRI</h2>
                    <p>
                        Unggah citra MRI untuk mendapatkan kelas prediksi dan
                        probabilitas untuk setiap kelas tumor.
                    </p>
                </div>

                <a href="predict.php" class="primary-button">
                    Klasifikasikan MRI →
                </a>
            </div>

            <p class="disclaimer">
                Sistem ini merupakan alat bantu penelitian dan bukan
                pengganti diagnosis tenaga medis profesional.
            </p>

        </section>

        <section id="tentang" class="content-section">

            <div class="section-heading">
                <div>
                    <h2>Tentang Proyek</h2>
                    <p>Ringkasan penelitian, dataset, metode, dan keterbatasan sistem.</p>
                </div>
            </div>

            <div class="about-content-grid">
                <article class="chart-card about-card about-intro">
                    <span class="hero-tag">PROFIL PENELITIAN</span>
                    <h3>Brain Tumor Analysis</h3>
                    <p>
                        Brain Tumor Analysis merupakan sebuah sistem penelitian berbasis
                        teknologi pengolahan citra dan deep learning yang dikembangkan
                        untuk melakukan klasifikasi citra Magnetic Resonance Imaging
                        (MRI) otak. Sistem ini menggunakan metode Convolutional Neural
                        Network (CNN) untuk mempelajari karakteristik gambar MRI dan
                        mengelompokkannya ke dalam empat kategori, yaitu Glioma,
                        Meningioma, No Tumor, dan Pituitary.
                    </p>
                    <p>
                        Pengembangan sistem ini bertujuan untuk menerapkan teknologi
                        kecerdasan buatan dalam proses analisis citra medis, khususnya
                        untuk membantu mengenali pola pada gambar MRI otak melalui
                        proses klasifikasi otomatis.
                    </p>
                </article>

                <article class="chart-card about-card about-dataset">
                    <h3>Informasi Dataset</h3>
                    <p>
                        Dataset berisi citra MRI otak untuk training dan testing,
                        dengan empat kategori klasifikasi.
                    </p>

                    <div class="dataset-info-grid">
                        <div class="dataset-info-item">
                            <span aria-hidden="true">▧</span>
                            <strong>7.153</strong>
                            <small>Total gambar MRI</small>
                        </div>
                        <div class="dataset-info-item">
                            <span aria-hidden="true">◈</span>
                            <strong>4</strong>
                            <small>Kategori klasifikasi</small>
                        </div>
                        <div class="dataset-info-item">
                            <span aria-hidden="true">▤</span>
                            <strong>5.723</strong>
                            <small>Data training</small>
                        </div>
                        <div class="dataset-info-item">
                            <span aria-hidden="true">▣</span>
                            <strong>1.430</strong>
                            <small>Data testing</small>
                        </div>
                    </div>

                    <div class="about-category-list">
                        <h4>Kategori klasifikasi</h4>
                        <div class="about-category-tags">
                            <?php foreach ($categories as $category): ?>
                                <span><?= h($category['name']) ?></span>
                            <?php endforeach; ?>
                        </div>
                    </div>

                    <div class="about-image-grid">
                        <?php foreach ($categories as $key => $category): ?>
                            <figure class="about-image-card">
                                <?php if ($aboutSamples[$key]): ?>
                                    <img src="<?= h($aboutSamples[$key]) ?>"
                                         alt="Contoh MRI kategori <?= h($category['name']) ?>"
                                         loading="eager"
                                         decoding="async">
                                <?php else: ?>
                                    <div class="image-placeholder">Gambar tidak tersedia</div>
                                <?php endif; ?>
                                <figcaption><?= h($category['name']) ?></figcaption>
                            </figure>
                        <?php endforeach; ?>
                    </div>
                </article>

                <article class="chart-card about-card">
                    <h3>Tujuan Penelitian</h3>
                    <ol>
                        <li>Mengembangkan sistem klasifikasi citra MRI otak menggunakan metode CNN.</li>
                        <li>Mengidentifikasi dan mengelompokkan gambar MRI ke dalam empat kategori.</li>
                        <li>Menganalisis kemampuan model dalam mengenali pola gambar berdasarkan data training.</li>
                        <li>Mengevaluasi performa model menggunakan data testing.</li>
                        <li>Menampilkan hasil analisis dan visualisasi data melalui dashboard berbasis web.</li>
                    </ol>
                </article>

                <article class="chart-card about-card">
                    <h3>Metode yang Digunakan</h3>
                    <p>
                        Metode utama yang digunakan dalam penelitian ini adalah
                        Convolutional Neural Network (CNN). CNN merupakan salah satu
                        metode deep learning yang dirancang untuk mengolah data
                        berbentuk gambar.
                    </p>
                    <p>
                        Proses klasifikasi dilakukan melalui beberapa tahapan, yaitu
                        pengumpulan dataset, preprocessing gambar, pembentukan model
                        CNN, pelatihan model, dan evaluasi menggunakan data testing.
                        Model kemudian menghasilkan prediksi berdasarkan pola visual
                        yang telah dipelajari selama proses pelatihan.
                    </p>
                </article>

                <article class="chart-card about-card">
                    <h3>Teknologi yang Digunakan</h3>
                    <ul>
                        <li><strong>Python</strong> untuk pengolahan data dan pengembangan model CNN.</li>
                        <li><strong>TensorFlow dan Keras</strong> untuk membangun serta melatih model deep learning.</li>
                        <li><strong>MySQL</strong> sebagai sistem manajemen basis data.</li>
                        <li><strong>PHP</strong> untuk pengembangan dashboard berbasis web.</li>
                        <li><strong>HTML, CSS, dan JavaScript</strong> untuk tampilan dan interaksi antarmuka.</li>
                    </ul>
                </article>

                <article class="chart-card about-card">
                    <h3>Batasan Sistem</h3>
                    <p>
                        Sistem Brain Tumor Analysis dikembangkan untuk kebutuhan
                        penelitian dan pembelajaran dalam penerapan deep learning
                        pada klasifikasi citra MRI otak. Hasil klasifikasi yang
                        ditampilkan merupakan prediksi model berdasarkan pola gambar
                        yang dipelajari dari dataset, sehingga tidak dapat dijadikan
                        sebagai diagnosis medis atau pengganti pemeriksaan oleh dokter.
                    </p>
                </article>
            </div>

        </section>

        <footer class="footer">
            <strong>Brain Tumor Analysis</strong>
            <span>Dashboard Penelitian Klasifikasi Citra MRI Otak</span>
            <span>Hasil sistem bukan diagnosis medis.</span>
        </footer>

    </main>

</div>

<script>
window.brainTumorGallery = <?= json_encode(
    $galleryImages,
    JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT
) ?>;
</script>
<script src="assets/app.js?v=<?= filemtime(__DIR__ . '/assets/app.js') ?>"></script>

</body>
</html>
