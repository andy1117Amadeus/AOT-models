$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $folder='full-cut'
    $files=foreach($i in 0..21) {
        $part='reels/{0:d2}.mp4' -f $i
        if(!(Test-Path -LiteralPath (Join-Path $folder $part))){throw "Missing $part"}
        "file '$part'"
    }
    $files | Set-Content -LiteralPath full-cut/sequence.txt -Encoding ascii
    $filter='[1:a:0]atrim=end_sample=4324000,asetpts=N/SR/TB,volume=0.51[score];[2:a:0]volume=0.70[fx];[score][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.902:level=false:latency=true,atrim=end_sample=4324000,asetpts=N/SR/TB[a]'
    ffmpeg -v error -xerror -y -f concat -safe 0 -i full-cut/sequence.txt -i sources/opening-7-Tmyd04xkr6E.webm -i full-cut/foley.wav -filter_complex $filter -map 0:v:0 -map '[a]' -c:v copy -bsf:v 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1' -ar 48000 -c:a aac -b:a 320k -movflags +faststart -movie_timescale 48000 -metadata 'title=The Rumbling | When the Walls Fell' full-cut/the-rumbling.mp4
    if($LASTEXITCODE){throw 'Assembly failed'}
    ffprobe -v error -show_entries stream=duration,duration_ts,time_base,start_time,nb_frames,width,height,r_frame_rate,channels,sample_rate -of json full-cut/the-rumbling.mp4
} finally {
    Pop-Location
}
