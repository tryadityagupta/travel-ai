param(
    [Parameter(Mandatory = $true)]
    [string]$Text
)

Add-Type -AssemblyName System.Speech
$synthesizer = [System.Speech.Synthesis.SpeechSynthesizer]::new()
$synthesizer.Speak($Text)
$synthesizer.Dispose()
