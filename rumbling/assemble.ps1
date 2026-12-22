param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$correct = Join-Path $PSScriptRoot 'sources/opening-7-Tmyd04xkr6E.webm'
Push-Location -LiteralPath $PSScriptRoot
try {
Get-Command ffmpeg,ffprobe -CommandType Application -ErrorAction Stop | Out-Null
$inputs = @($correct, 'effects.wav') + @(0..20 | ForEach-Object { 'reels/{0:d2}.mp4' -f $_ })
foreach ($file in $inputs) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing input $file" }
}
$rate = ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of default=nw=1:nk=1 $correct
if ($LASTEXITCODE -ne 0 -or $rate -ne '48000') { throw 'Expected a 48 kHz soundtrack.' }
if ($CheckOnly) {
    Write-Output 'Found 21 draft reels, effects and the local 48 kHz opening. No output written.'
    return
}
0..20 | ForEach-Object { "file 'reels/{0:d2}.mp4'" -f $_ } | Set-Content -Encoding ascii reels.txt
ffmpeg -v error -y -f concat -safe 0 -i reels.txt -map 0:v -c:v copy vision.mp4
if ($LASTEXITCODE) { throw 'Failed to join reels.' }
ffmpeg -v error -y -i $correct -i effects.wav -filter_complex "[0:a]atrim=end_sample=4324000,asetpts=N/SR/TB,volume=0.45[ost];[1:a]volume=0.68[fx];[ost][fx]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.915:level=false:latency=true,atrim=end_sample=4324000[mix]" -map "[mix]" -c:a aac -b:a 320k mix.m4a
if ($LASTEXITCODE) { throw 'Failed to mix audio.' }
ffmpeg -v error -y -i vision.mp4 -i mix.m4a -map 0:v -map 1:a -c copy -metadata title="The Rumbling | 地鸣" -movflags +faststart the-rumbling.mp4
if ($LASTEXITCODE) { throw 'Failed to mux the scored draft.' }
ffmpeg -v error -y -i vision.mp4 -i effects.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -metadata title="The Rumbling | Effects only" -movflags +faststart rumbling-effects.mp4
if ($LASTEXITCODE) { throw 'Failed to mux the effects draft.' }
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames,channels,sample_rate the-rumbling.mp4
if ($LASTEXITCODE) { throw 'Failed to inspect the scored draft.' }
Get-Item the-rumbling.mp4 | Select-Object Name,Length
} finally {
    Pop-Location
}
