<?php
session_start();
header('Content-Type: application/json');

$rawInput = file_get_contents('php://input');
$payload  = json_decode($rawInput, true);

if (!$payload || !isset($payload['action'])) {
    http_response_code(400);
    echo json_encode(['status' => 'error', 'message' => 'Invalid JSON payload']);
    exit;
}

// Inject authenticated device author & TRUST-SHELL session context
$payload['author']          = $_SESSION['device_user'] ?? 'Unknown_Device_User';
$payload['module']          = $_SESSION['module'] ?? 'LEO/Forensics';
$payload['safety_disabled'] = $_SESSION['safety_disabled'] ?? false;

// Route hardware audio/video I/O commands to AudioVideoEngine-CPP bridge, others to Python API
$targetUrl = ($payload['action'] === 'hw_voice_stream')
    ? 'http://127.0.0.1:9090/av_engine'
    : 'http://127.0.0.1:8000/api/v1/execute';

$ch = curl_init($targetUrl);
curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_POST           => true,
    CURLOPT_HTTPHEADER     => ['Content-Type: application/json'],
    CURLOPT_POSTFIELDS     => json_encode($payload),
    CURLOPT_TIMEOUT        => 30,
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$curlErr  = curl_error($ch);
curl_close($ch);

if ($curlErr) {
    http_response_code(502);
    echo json_encode(['status' => 'error', 'message' => "Backend link error: $curlErr"]);
    exit;
}

http_response_code($httpCode ?: 200);
echo $response;
