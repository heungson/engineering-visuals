Set-Location $PSScriptRoot
Add-Type -AssemblyName System.Speech
$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice.SelectVoice('Microsoft Zira Desktop')
$voice.Rate = -2
$i = 0
Get-Content script.txt -Encoding UTF8 | ForEach-Object {
    $voice.SetOutputToWaveFile("$PWD/$i.wav")
    $voice.Speak($_)
    $voice.SetOutputToNull()
    $i++
}
$voice.Dispose()
