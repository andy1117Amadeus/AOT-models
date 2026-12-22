$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$movie='shiganshina-walkthrough.mp4'
$music='walkthrough-music.m4a'
$final='shiganshina-with-music.mp4'
& ffmpeg -v error -n -i $movie -i $music -map 0:v:0 -map 1:a:0 -c copy -metadata 'title=Shiganshina | District Walkthrough' -metadata:s:a:0 'title=YOUSEEBIGGIRL/T-T — Vogel im Käfig 2.0 (Anime Version) • walkthrough edit' -movflags +faststart $final
if($LASTEXITCODE -ne 0){throw 'Mux failed'}
& ffmpeg -v error -xerror -i $final -map 0:v -map 0:a -f null -
if($LASTEXITCODE -ne 0){throw 'Decode failed'}
$probe=& ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames,avg_frame_rate,channels,sample_rate,bit_rate,start_time -of json $final | ConvertFrom-Json
$probe.streams | Format-List
$v=$probe.streams[0];$a=$probe.streams[1]
if ($v.nb_frames -ne 2700 -or $v.width -ne 1920 -or $v.height -ne 1080 -or $v.avg_frame_rate -ne '24/1' -or $a.channels -ne 2 -or $a.sample_rate -ne 48000 -or [double]$a.duration -ne 112.5 -or [double]$v.duration -ne 112.5){throw 'Duration or stream error'}
$hash0=& ffmpeg -v error -i $movie -map 0:v -c copy -f hash -
$hash1=& ffmpeg -v error -i $final -map 0:v -c copy -f hash -
if (!$hash1 -or ($hash0 -ne $hash1)){throw 'Video mismatch'}
Write-Output "Video content matches $hash1"

