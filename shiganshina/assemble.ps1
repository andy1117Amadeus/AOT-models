# Assemble the eight native 24 fps shots with 12-frame dissolves.
param([string]$OutputName='shiganshina-walkthrough.mp4')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$frames=@(252,348,300,444,396,396,348,300)
$inputs=@()
$fc=@()
$culture=[Globalization.CultureInfo]::InvariantCulture
$off=0
for ($i=0;$i -lt $frames.Count;$i++) {
  for($f=0;$f -lt $frames[$i];$f++){
    $frame=Join-Path $PSScriptRoot ('frames/{0}-{1:D4}.png' -f $i,$f)
    if(-not [IO.File]::Exists($frame)){throw "Missing frame $frame"}
  }
  $inputs+=@('-framerate','24','-start_number','0','-i',"frames/$i-%04d.png")
  $fc+="[$($i):v]settb=1/24,setpts=PTS-STARTPTS,format=gbrp[p$i]"
}
$prev='[p0]'
for ($i=1;$i -lt $frames.Count;$i++){
  $off+=$frames[$i-1]-12
  $time=($off/24).ToString('0.000',$culture)
  $fc+="$prev[p$i]xfade=transition=fade:duration=0.5:offset=$time[x$i]"
  $prev="[x$i]"
}
$fc+="$prev" + 'fade=t=in:st=0:d=0.8,fade=t=out:st=111.3:d=1.2,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p[v]'
$staged='video-in-progress.mp4'
if (Test-Path -LiteralPath $OutputName){throw 'An export with this name already exists'}
& ffmpeg -v warning -y -filter_complex_threads 6 @inputs -filter_complex ($fc -join ';') -map '[v]' -an -c:v libx264 -threads 12 -crf 15 -preset slow -r 24 -color_range tv -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -metadata 'title=Shiganshina | Before the Fall' -movflags +faststart -progress encode-progress.txt $staged
if($LASTEXITCODE -ne 0){throw 'Video encode failed'}
$probe=& ffprobe -v error -count_frames -show_entries stream=codec_name,nb_read_frames,duration,width,height,avg_frame_rate -of json $staged | ConvertFrom-Json
$probe.streams | Format-List
$v=$probe.streams[0]
if($v.nb_read_frames -ne 2700 -or $v.width -ne 1920 -or $v.height -ne 1080 -or $v.avg_frame_rate -ne '24/1'){throw 'Failed stream check'}
Move-Item -LiteralPath $staged -Destination $OutputName
Write-Output 'Master verified'

