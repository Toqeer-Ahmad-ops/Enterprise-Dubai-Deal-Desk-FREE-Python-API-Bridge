param([string]$BaseUrl = "http://127.0.0.1:8000") # Allow local Uvicorn now and Docker later
$ErrorActionPreference = "Stop" # Stop the proof immediately on any failed request
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8 # Use UTF-8 console output

function Invoke-Score { # Define one reusable scoring request function
    param([hashtable]$Payload) # Accept the lead payload as a hashtable
    $json = $Payload | ConvertTo-Json -Depth 5 # Convert the hashtable to JSON
    $bodyBytes = [System.Text.Encoding]::UTF8.GetBytes($json) # Encode request JSON as UTF-8 bytes
    $response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "$BaseUrl/v1/leads/score" -ContentType "application/json; charset=utf-8" -Body $bodyBytes # POST JSON and keep raw response bytes
    $responseText = [System.Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) # Decode response bytes as UTF-8 so Arabic stays Arabic
    return $responseText | ConvertFrom-Json # Convert decoded JSON text to a PowerShell object
} # End the scoring request function

function Assert-Equal { # Define one reusable assertion function
    param($Actual, $Expected, [string]$Name) # Accept actual value, expected value, and check name
    if ($Actual -ne $Expected) { throw "$Name expected $Expected but got $Actual" } # Fail loudly when values differ
} # End the assertion function

function Assert-Arabic { # Define the Arabic message assertion
    param([string]$Text, [string]$Name) # Accept message text and check name
    if ($Text -notmatch '[\u0600-\u06FF]') { throw "$Name does not contain Arabic text" } # Fail when no Arabic characters exist
} # End the Arabic assertion function

function Show-Result { # Define clean result printing without console mojibake
    param($Result) # Accept one scoring response object
    [pscustomobject]@{ score = $Result.score; band = $Result.band; reasons = ($Result.reasons -join ","); needs_human = $Result.needs_human; message_en = $Result.message_en; message_ar = "Arabic verified"; version = $Result.version } | ConvertTo-Json -Depth 5 # Print selected proof fields as JSON
} # End clean result printing

$health = Invoke-RestMethod -Method Get -Uri "$BaseUrl/health" # Call the live health endpoint
Assert-Equal $health.status "ok" "health.status" # Health status must be ok
Assert-Equal $health.service "lead-scoring-api" "health.service" # Health service name must match
Assert-Equal $health.version "1.0.1" "health.version" # Health version must match
Write-Host "HEALTH: PASS" # Print the health proof result
$health | ConvertTo-Json -Depth 5 # Print the full health JSON

$hotPayload = @{ business_id = "demo-biz"; external_ref = "ORD-9001"; budget_aed = 2000000; location = "Dubai Marina"; bedrooms = 2; timeline_days = 7; source = "whatsapp" } # Build the locked Hot payload
$hot = Invoke-Score $hotPayload # Send the Hot payload to the live API
Assert-Equal $hot.score 93 "hot.score" # Hot score must be 93
Assert-Equal $hot.band "Hot" "hot.band" # Hot band must be Hot
Assert-Equal $hot.needs_human $false "hot.needs_human" # Hot prime location must not need human review
Assert-Arabic $hot.message_ar "hot.message_ar" # Hot Arabic message must contain Arabic
Write-Host "HOT: PASS" # Print the Hot proof result
Show-Result $hot # Print the clean Hot result

$warmPayload = @{ business_id = "demo-biz"; external_ref = "ORD-9002"; budget_aed = 1000000; location = "JVC"; bedrooms = 1; timeline_days = 90; source = "web" } # Build the locked Warm payload
$warm = Invoke-Score $warmPayload # Send the Warm payload to the live API
Assert-Equal $warm.score 59 "warm.score" # Warm score must be 59
Assert-Equal $warm.band "Warm" "warm.band" # Warm band must be Warm
Assert-Equal $warm.needs_human $false "warm.needs_human" # Warm known location must not need human review
Assert-Arabic $warm.message_ar "warm.message_ar" # Warm Arabic message must contain Arabic
Write-Host "WARM: PASS" # Print the Warm proof result
Show-Result $warm # Print the clean Warm result

$coldPayload = @{ business_id = "demo-biz"; external_ref = "ORD-9003"; language = "ar"; budget_aed = 400000; location = "Unknown Area"; bedrooms = 0; timeline_days = 365; source = "other" } # Build the locked Cold unknown payload
$cold = Invoke-Score $coldPayload # Send the Cold payload to the live API
Assert-Equal $cold.score 20 "cold.score" # Cold score must be 20
Assert-Equal $cold.band "Cold" "cold.band" # Cold band must be Cold
Assert-Equal $cold.needs_human $true "cold.needs_human" # Unknown location must need human review
Assert-Arabic $cold.message_ar "cold.message_ar" # Cold Arabic message must contain Arabic
Write-Host "COLD: PASS" # Print the Cold proof result
Show-Result $cold # Print the clean Cold result

$invalidPayload = $hotPayload.Clone() # Copy the Hot payload for the invalid test
$invalidPayload.language = "fr" # Set an unsupported language
try { # Start the expected failure block
    $invalidResult = Invoke-Score $invalidPayload # Send the invalid language payload
    throw "Invalid language expected HTTP 422 but request succeeded" # Fail if the API accepts invalid language
} catch { # Catch the expected HTTP error
    if ($_.Exception.Response -and [int]$_.Exception.Response.StatusCode -eq 422) { # Check for HTTP 422
        Write-Host "INVALID LANGUAGE: 422 PASS" # Print the validation proof result
    } else { # Handle any non-422 failure
        throw # Rethrow the real failure without hiding it
    } # End the status code check
} # End the expected failure block

Write-Host "POWERSHELL PROOF: PASS" # Print the final live proof result