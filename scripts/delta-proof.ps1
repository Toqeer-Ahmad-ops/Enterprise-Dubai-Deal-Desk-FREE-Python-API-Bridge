param([string]$BaseUrl = "http://127.0.0.1:8001") # Default to the Docker proof port
$ErrorActionPreference = "Stop" # Stop immediately on any failed request
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8 # Use UTF-8 console output

function Invoke-Score { # Define the UTF-8 safe scoring request
    param([hashtable]$Payload) # Accept one structured lead payload
    $json = $Payload | ConvertTo-Json -Depth 5 # Convert payload to JSON text
    $bodyBytes = [System.Text.Encoding]::UTF8.GetBytes($json) # Encode request JSON as UTF-8 bytes
    $response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "$BaseUrl/v1/leads/score" -ContentType "application/json; charset=utf-8" -Body $bodyBytes # POST payload and keep raw response bytes
    $responseText = [System.Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) # Decode response bytes as UTF-8
    return $responseText | ConvertFrom-Json # Convert decoded JSON to an object
} # End scoring request function

function Get-OldBand { # Define old n8n stub band thresholds
    param([int]$Score) # Accept old stub score
    if ($Score -ge 70) { return "Hot" } # Old Hot threshold is 70
    if ($Score -ge 40) { return "Warm" } # Old Warm threshold is 40
    return "Cold" # Below 40 is Cold
} # End old band function

function Get-OldScore { # Define old n8n stub signal scoring
    param([hashtable]$Signals) # Accept old message signal flags
    $score = 0 # Start old score at zero
    if ($Signals.location) { $score += 25 } # Old location mention adds 25
    if ($Signals.budget) { $score += 30 } # Old budget mention adds 30
    if ($Signals.intent) { $score += 20 } # Old buying intent adds 20
    if ($Signals.detail) { $score += 10 } # Old detail length over 15 adds 10
    if ($Signals.urgency) { $score += 15 } # Old urgency adds 15
    return $score # Return old stub score
} # End old score function

$cases = @( # Start the delta case list
    @{ name = "hot_locked"; signals = @{ location = $true; budget = $true; intent = $true; detail = $true; urgency = $true }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-01"; budget_aed = 2000000; location = "Dubai Marina"; bedrooms = 2; timeline_days = 7; source = "whatsapp" } } # Locked Hot case
    @{ name = "warm_locked"; signals = @{ location = $true; budget = $true; intent = $true; detail = $true; urgency = $false }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-02"; budget_aed = 1000000; location = "JVC"; bedrooms = 1; timeline_days = 90; source = "web" } } # Locked Warm case
    @{ name = "cold_unknown"; signals = @{ location = $false; budget = $true; intent = $false; detail = $true; urgency = $false }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-03"; language = "ar"; budget_aed = 400000; location = "Unknown Area"; bedrooms = 0; timeline_days = 365; source = "other" } } # Locked Cold unknown case
    @{ name = "no_signal"; signals = @{ location = $false; budget = $false; intent = $false; detail = $false; urgency = $false }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-04"; budget_aed = 100000; location = "Unknown Area"; bedrooms = 0; timeline_days = 365; source = "other" } } # No old message signals
    @{ name = "prime_urgent"; signals = @{ location = $true; budget = $false; intent = $true; detail = $true; urgency = $true }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-05"; budget_aed = 500000; location = "Dubai Marina"; bedrooms = 2; timeline_days = 7; source = "whatsapp" } } # Prime urgent, old message omitted budget
    @{ name = "known_only"; signals = @{ location = $true; budget = $false; intent = $false; detail = $true; urgency = $false }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-06"; budget_aed = 400000; location = "JVC"; bedrooms = 0; timeline_days = 365; source = "other" } } # Known location only
    @{ name = "unknown_rich_urgent"; signals = @{ location = $false; budget = $true; intent = $true; detail = $true; urgency = $true }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-07"; budget_aed = 2000000; location = "Unknown Area"; bedrooms = 2; timeline_days = 7; source = "web" } } # Unknown location, high budget, urgent
    @{ name = "family_referral"; signals = @{ location = $true; budget = $true; intent = $false; detail = $true; urgency = $false }; payload = @{ business_id = "demo-biz"; external_ref = "DELTA-08"; budget_aed = 1500000; location = "JVC"; bedrooms = 3; timeline_days = 30; source = "referral" } } # Known location, family size, referral
) # End delta case list

$rows = @() # Start empty result rows
$agree = 0 # Start agreement count at zero
foreach ($case in $cases) { # Loop through every delta case
    $oldScore = Get-OldScore $case.signals # Compute old stub score from message signals
    $oldBand = Get-OldBand $oldScore # Compute old stub band
    $api = Invoke-Score $case.payload # Score the structured payload with the Docker API
    $same = $oldBand -eq $api.band # Compare old band with API band
    if ($same) { $agree += 1 } # Count tier agreement
    $rows += [pscustomobject]@{ case = $case.name; old_score = $oldScore; old_band = $oldBand; api_score = $api.score; api_band = $api.band; agree = $same; needs_human = $api.needs_human } # Add one delta row
} # End delta loop

$rows | Format-Table -AutoSize # Print the delta table
Write-Host "TIER AGREEMENT: $agree/$($cases.Count)" # Print real tier agreement as n/N