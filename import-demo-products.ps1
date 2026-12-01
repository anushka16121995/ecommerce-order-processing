
$ErrorActionPreference = "Stop"

$apiUrl = "http://localhost:8080/api/products"
$csvPath = Join-Path $PSScriptRoot "demo-data\products.csv"
$outputPath = Join-Path $PSScriptRoot "demo-data\imported-products.csv"

if (-not (Test-Path $csvPath)) {
    throw "Cannot find products.csv at $csvPath"
}

$products = @(Import-Csv $csvPath)

# Load existing products so rerunning the script does not duplicate them.
$existing = @(Invoke-RestMethod -Uri $apiUrl -Method GET)

$existingByName = @{}

foreach ($product in $existing) {
    $existingByName[$product.name] = $product
}

$results = @()
$created = 0
$skipped = 0
$failed = 0

foreach ($product in $products) {

    Write-Host "Processing $($product.sku): $($product.name)"

    if ($existingByName.ContainsKey($product.name)) {

        $saved = $existingByName[$product.name]
        $skipped++

        Write-Host "Already exists. Skipping."

    } else {

        $body = @{
            name = $product.name
            description = $product.description
            price = [decimal]::Parse(
                $product.price,
                [System.Globalization.CultureInfo]::InvariantCulture
            )
            stockQuantity = [int]$product.stockQuantity
        } | ConvertTo-Json

        try {
            $saved = Invoke-RestMethod `
                -Uri $apiUrl `
                -Method POST `
                -ContentType "application/json" `
                -Body $body

            $existingByName[$product.name] = $saved
            $created++

            Write-Host "Created product ID: $($saved.id)"

        } catch {
            $failed++
            Write-Host "FAILED: $($_.Exception.Message)"
            continue
        }
    }

    $results += [PSCustomObject]@{
        id = $saved.id
        sku = $product.sku
        name = $product.name
        category = $product.category
        imageUrl = $product.imageUrl
        price = $product.price
    }
}

$results | Export-Csv `
    -Path $outputPath `
    -NoTypeInformation `
    -Encoding UTF8

Write-Host ""
Write-Host "========== IMPORT SUMMARY =========="
Write-Host "Total CSV products: $($products.Count)"
Write-Host "New products created: $created"
Write-Host "Existing products skipped: $skipped"
Write-Host "Failed imports: $failed"
Write-Host "Catalog mappings saved: $($results.Count)"
Write-Host "Output: $outputPath"
