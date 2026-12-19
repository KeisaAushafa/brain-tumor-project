
<?php
/**
 * Koneksi database Brain Tumor Analysis
 */

mysqli_report(MYSQLI_REPORT_OFF);

$DB_HOST = "localhost";
$DB_USER = "root";
$DB_PASS = "";
$DB_NAME = "brain_tumor_db";
$DB_PORT = 3306;

$conn = new mysqli(
    $DB_HOST,
    $DB_USER,
    $DB_PASS,
    $DB_NAME,
    $DB_PORT
);

if ($conn->connect_error) {
    $databaseError = $conn->connect_error;
    $conn = null;
} else {
    $conn->set_charset("utf8mb4");
    $databaseError = null;
}
