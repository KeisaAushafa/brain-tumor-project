
<?php

require_once __DIR__ . "/db.php";

echo "<h1>Koneksi Database Berhasil!</h1>";

$sql = "SELECT COUNT(*) AS total FROM images";
$result = $conn->query($sql);

if (!$result) {
    die("Query gagal: " . $conn->error);
}

$data = $result->fetch_assoc();

echo "<h3>Total Dataset: " . $data['total'] . "</h3>";

$sql = "
    SELECT label, COUNT(*) AS total
    FROM images
    GROUP BY label
    ORDER BY label
";

$result = $conn->query($sql);

echo "<h2>Distribusi Kategori Tumor Otak</h2>";

echo "<table border='1' cellpadding='10'>";
echo "<tr><th>Kategori</th><th>Jumlah</th></tr>";

while ($row = $result->fetch_assoc()) {
    echo "<tr>";
    echo "<td>" . htmlspecialchars($row['label']) . "</td>";
    echo "<td>" . $row['total'] . "</td>";
    echo "</tr>";
}

echo "</table>";

$conn->close();

?>
