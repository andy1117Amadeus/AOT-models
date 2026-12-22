param([switch]$AudioOnly)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    # The foreground flash on frame 127 coincides with the impact at 41.28.
    # Bring the submerged effects forward from the earlier arrangement.
    $mix = @(
        '[0:a:0]atrim=start=36.03:duration=11,asetpts=N/SR/TB,volume=0.55[ost]'
        '[1:a:0]asplit=2[surface][depth]'
        '[surface]atrim=start=36.03:duration=8.12,asetpts=N/SR/TB[air]'
        '[depth]atrim=start=33.15:duration=3,asetpts=N/SR/TB[sea]'
        '[air][sea]acrossfade=d=0.12,volume=0.79[effects]'
        '[ost][effects]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9:level=false:latency=true,afade=in:d=0.23,afade=out:st=10.43:d=0.57,atrim=end_sample=528000[mix]'
    ) -join ';'
    ffmpeg -v error -y -i sources/opening-7-Tmyd04xkr6E.webm -i effects.wav -filter_complex $mix -map '[mix]' -ar 48000 -c:a pcm_s24le motion/offshore.wav
    if ($LASTEXITCODE) { throw 'Offshore audio mix failed' }
    if ($AudioOnly) { return }
    foreach ($n in 1..264) {
        $file = 'motion/preview/{0:d4}.png' -f $n
        if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing $file" }
    }
    ffmpeg -v error -xerror -y -framerate 24 -start_number 1 -i 'motion/preview/%04d.png' -i motion/offshore.wav -map 0:v:0 -map 1:a:0 -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1' -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -crf 16 -preset medium -c:a aac -b:a 256k -t 11 -movflags +faststart -metadata 'title=The Rumbling | Offshore - Motion study' motion/offshore.mp4
    if ($LASTEXITCODE) { throw 'Offshore video encode failed' }
    ffmpeg -v error -xerror -i motion/offshore.mp4 -map 0:v -map 0:a -f null -
    if ($LASTEXITCODE) { throw 'Decode failed' }
    $result=ffprobe -v error -count_frames -show_entries stream=codec_name,nb_read_frames,channels,duration,width,height,r_frame_rate -of json motion/offshore.mp4 | ConvertFrom-Json
    $result.streams | Format-Table
    if ($result.streams[0].nb_read_frames -ne 264 -or $result.streams[1].channels -ne 2 -or
        [math]::Abs([double]$result.streams[1].duration-11) -gt 0.001) { throw 'Unexpected duration or channel count' }
} finally {
    Pop-Location
}
