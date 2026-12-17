
<?php
error_reporting(E_ALL);
ini_set('display_errors', 1);

echo "<h1>TES PHP BERHASIL!</h1>";

$conn = new mysqli(
    "localhost",
    "root",
    "",
    "brain_tumor_db"
);

if ($conn->connect_error) {
    die("Koneksi database gagal: " . $conn->connect_error);
}

echo "<h2>Koneksi MySQL BERHASIL!</h2>";

$sql = "SELECT COUNT(*) AS total FROM images";
$result = $conn->query($sql);

if ($result) {
    $data = $result->fetch_assoc();

    echo "<h3>Total Dataset MRI: "
        . $data['total'] . "</h3>";
} else {
    echo "Query gagal: " . $conn->error;
}

$conn->close();
?>
