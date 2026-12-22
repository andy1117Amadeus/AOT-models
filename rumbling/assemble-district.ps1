$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $folder='district-cut'
    foreach ($i in 5,6,7,8,9,10,20){
        $n='reels/{0:d2}.mp4' -f $i
        Copy-Item -LiteralPath (Join-Path 'full-cut' $n) -Destination (Join-Path $folder $n)
    }
    $files=foreach($i in 0..21) {
        $part='reels/{0:d2}.mp4' -f $i
        if(!(Test-Path -LiteralPath (Join-Path $folder $part))){throw "Missing $part"}
        "file '$part'"
    }
    $files | Set-Content -LiteralPath district-cut/sequence.txt -Encoding ascii
    ffmpeg -v error -xerror -y -f concat -safe 0 -i district-cut/sequence.txt -i full-cut/the-rumbling.mp4 -map 0:v:0 -map 1:a:0 -c copy -bsf:v 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1' -movflags +faststart -movie_timescale 48000 -metadata 'title=The Rumbling | When the Walls Fell (District Cut)' district-cut/the-rumbling.mp4
    if($LASTEXITCODE){throw 'Assembly failed'}
    ffprobe -v error -show_entries stream=duration,duration_ts,time_base,start_time,nb_frames,width,height,r_frame_rate,channels,sample_rate -of json district-cut/the-rumbling.mp4
} finally {
    Pop-Location
}
