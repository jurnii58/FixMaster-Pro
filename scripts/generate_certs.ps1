# PowerShell helper to generate localhost TLS certificates for development.
# Tries to use mkcert (recommended). If not found, tries OpenSSL (if installed).

$certsDir = Join-Path -Path $PSScriptRoot -ChildPath "..\certs" | Resolve-Path -Relative
New-Item -ItemType Directory -Force -Path $certsDir | Out-Null

function Run-Mkcert {
    Write-Host "mkcert encontrado — generando certificados..."
    mkcert -install
    mkcert -cert-file (Join-Path $certsDir 'cert.pem') -key-file (Join-Path $certsDir 'key.pem') localhost 127.0.0.1 ::1
    Write-Host "Certificados generados en: $certsDir"
}

function Run-OpenSSL {
    Write-Host "mkcert no encontrado. Intentando con OpenSSL..."
    $cfg = @"
[req]
distinguished_name = req_distinguished_name
x509_extensions = v3_req
prompt = no

[req_distinguished_name]
CN = localhost

[v3_req]
subjectAltName = @alt_names

[alt_names]
DNS.1 = localhost
IP.1 = 127.0.0.1
IP.2 = ::1
"@
    $cfgPath = Join-Path $certsDir 'openssl_local.cnf'
    $cfg | Out-File -FilePath $cfgPath -Encoding ascii

    $keyPath = Join-Path $certsDir 'key.pem'
    $certPath = Join-Path $certsDir 'cert.pem'

    openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout $keyPath -out $certPath -config $cfgPath
    if ($LASTEXITCODE -eq 0) { Write-Host "Certificados generados en: $certsDir" } else { Write-Error "OpenSSL falló al generar certificados." }
}

# Main
if (Get-Command mkcert -ErrorAction SilentlyContinue) {
    Run-Mkcert
} elseif (Get-Command openssl -ErrorAction SilentlyContinue) {
    Run-OpenSSL
} else {
    Write-Error "No se encontró 'mkcert' ni 'openssl' en PATH. Instala mkcert (https://github.com/FiloSottile/mkcert) o OpenSSL and vuelve a ejecutar este script."
}
