<?php

$root = dirname(__DIR__);
$requestedFile = isset($_GET['file']) ? (string)$_GET['file'] : '';
$requestedFile = str_replace(['/', '\\'], DIRECTORY_SEPARATOR, $requestedFile);
$requestedFile = ltrim($requestedFile, DIRECTORY_SEPARATOR);

$allowedRoots = [
    $root . DIRECTORY_SEPARATOR . 'visualisasi',
    $root . DIRECTORY_SEPARATOR . 'hasil_model',
    $root . DIRECTORY_SEPARATOR . 'train',
    $root . DIRECTORY_SEPARATOR . 'test',
    $root . DIRECTORY_SEPARATOR . 'preprocessed',
    $root . DIRECTORY_SEPARATOR . 'website' . DIRECTORY_SEPARATOR . 'uploads'
];

$candidate = realpath($root . DIRECTORY_SEPARATOR . $requestedFile);

if ($candidate === false || !is_file($candidate)) {
    http_response_code(404);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'File gambar tidak ditemukan.';
    exit;
}

$allowed = false;
$candidateNormalized = str_replace(['/', '\\'], DIRECTORY_SEPARATOR, $candidate);

foreach ($allowedRoots as $allowedRoot) {
    $allowedRoot = realpath($allowedRoot);
    if ($allowedRoot === false) {
        continue;
    }

    $allowedRoot = rtrim(str_replace(['/', '\\'], DIRECTORY_SEPARATOR, $allowedRoot), DIRECTORY_SEPARATOR)
        . DIRECTORY_SEPARATOR;

    if (strpos($candidateNormalized, $allowedRoot) === 0) {
        $allowed = true;
        break;
    }
}

if (!$allowed) {
    http_response_code(403);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'Akses file ditolak.';
    exit;
}

$mime = mime_content_type($candidate);
$allowedMime = [
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/gif'
];

if (!in_array($mime, $allowedMime, true)) {
    http_response_code(415);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'Format file tidak didukung.';
    exit;
}

header('Content-Type: ' . $mime);
header('Content-Length: ' . filesize($candidate));
header('Cache-Control: public, max-age=86400');
readfile($candidate);
